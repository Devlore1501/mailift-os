#!/usr/bin/env python3
"""
Test della pipeline creative. Nessuna rete, nessuna API a pagamento: girano
su un DB temporaneo con dati sintetici.

Uso:
  python3 tests/test_pipeline.py
  python3 -m unittest discover tests -v
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import creative_db  # noqa: E402
import pipeline_config  # noqa: E402

_tmp: tempfile.TemporaryDirectory | None = None


def setUpModule() -> None:
    """Devia il DB su file temporaneo prima che qualunque test tocchi il vero."""
    global _tmp
    _tmp = tempfile.TemporaryDirectory()
    creative_db.DB_PATH = Path(_tmp.name) / "test.sqlite"


def tearDownModule() -> None:
    if _tmp:
        _tmp.cleanup()


def fresh_db():
    """DB vuoto con schema completo."""
    if creative_db.DB_PATH.exists():
        creative_db.DB_PATH.unlink()
    for suffix in ("-wal", "-shm"):
        p = Path(str(creative_db.DB_PATH) + suffix)
        if p.exists():
            p.unlink()
    conn = creative_db.connect()
    pipeline_config.ensure(conn)
    import creative_assets
    creative_assets.migrate_assets(conn)
    import creative_classifier
    creative_classifier.migrate_classifier(conn)
    return conn


def add_creative(conn, cid, *, angle=None, leads=0, spend=0.0, event="LEAD",
                 goal="OFFSITE_CONVERSIONS", adset_id="as1", headline="H", asset="a.jpg"):
    """Un creative con un adset e un giorno di risultati."""
    conn.execute("""INSERT OR REPLACE INTO adsets (adset_id, name, optimization_goal,
                    custom_event_type) VALUES (?,?,?,?)""",
                 (adset_id, "adset", goal, "" if event.startswith("goal:") else event))
    conn.execute("""INSERT INTO creatives (creative_id, account_id, ad_id, ad_name, adset_id,
                    headline, angle, asset_path, imported_at)
                    VALUES (?,?,?,?,?,?,?,?,?)""",
                 (cid, "act_1", f"ad_{cid}", f"Ad {cid}", adset_id, headline, angle,
                  asset, datetime.now().isoformat(timespec="seconds")))
    conn.execute("""INSERT INTO daily_results (creative_id, ad_id, day, spend, impressions,
                    clicks, leads) VALUES (?,?,?,?,?,?,?)""",
                 (cid, f"ad_{cid}", "2026-07-01", spend, 1000, 10, leads))
    conn.commit()


class TestConfig(unittest.TestCase):
    def setUp(self):
        self.conn = fresh_db()

    def tearDown(self):
        self.conn.close()

    def test_default_quando_non_impostato(self):
        self.assertEqual(pipeline_config.get("min_leads_for_verdict"), 50)
        self.assertIs(pipeline_config.get("generation_gate"), True)
        self.assertIs(pipeline_config.get("auto_publish"), False)

    def test_roundtrip_per_tipo(self):
        pipeline_config.set_("min_leads_for_verdict", "30")
        self.assertEqual(pipeline_config.get("min_leads_for_verdict"), 30)
        pipeline_config.set_("fatigue_freq_threshold", "1.5")
        self.assertEqual(pipeline_config.get("fatigue_freq_threshold"), 1.5)
        pipeline_config.set_("accounts", '["act_9"]')
        self.assertEqual(pipeline_config.get("accounts"), ["act_9"])
        pipeline_config.set_("classifier_model", "claude-sonnet-5")
        self.assertEqual(pipeline_config.get("classifier_model"), "claude-sonnet-5")

    def test_bool_accetta_forme_umane(self):
        for raw in ("false", "0", "no", "off"):
            pipeline_config.set_("generation_gate", raw)
            self.assertIs(pipeline_config.get("generation_gate"), False, raw)
        for raw in ("true", "1", "si", "sì", "yes", "on"):
            pipeline_config.set_("generation_gate", raw)
            self.assertIs(pipeline_config.get("generation_gate"), True, raw)

    def test_chiave_sconosciuta_rifiutata(self):
        with self.assertRaises(KeyError):
            pipeline_config.set_("chiave_inventata", "1")
        with self.assertRaises(KeyError):
            pipeline_config.get("chiave_inventata")

    def test_valore_non_valido_alza(self):
        with self.assertRaises(ValueError):
            pipeline_config.set_("min_leads_for_verdict", "molti")

    def test_reset_torna_al_default(self):
        pipeline_config.set_("min_leads_for_verdict", "5")
        pipeline_config.reset("min_leads_for_verdict")
        self.assertEqual(pipeline_config.get("min_leads_for_verdict"), 50)

    def test_all_config_segnala_override(self):
        pipeline_config.set_("import_days", "10")
        rows = {c["key"]: c for c in pipeline_config.all_config()}
        self.assertTrue(rows["import_days"]["overridden"])
        self.assertFalse(rows["variants_per_run"]["overridden"])

    def test_min_leads_legge_la_config(self):
        pipeline_config.set_("min_leads_for_verdict", "7")
        self.assertEqual(creative_db.min_leads(), 7)


class TestRuns(unittest.TestCase):
    def setUp(self):
        self.conn = fresh_db()

    def tearDown(self):
        self.conn.close()

    def test_start_finish_registra_durata(self):
        rid = pipeline_config.start_run("import", self.conn)
        pipeline_config.finish_run(rid, self.conn, "ok", summary="fatto")
        r = pipeline_config.recent_runs(1, self.conn)[0]
        self.assertEqual(r["status"], "ok")
        self.assertEqual(r["summary"], "fatto")
        self.assertIsNotNone(r["duration_s"])
        self.assertGreaterEqual(r["duration_s"], 0)

    def test_reconcile_chiude_i_run_orfani(self):
        pipeline_config.start_run("import", self.conn)
        n = pipeline_config.reconcile_runs(self.conn)
        self.assertEqual(n, 1)
        r = pipeline_config.recent_runs(1, self.conn)[0]
        self.assertEqual(r["status"], "interrupted")
        self.assertIsNotNone(r["finished_at"])

    def test_reconcile_non_tocca_i_run_chiusi(self):
        rid = pipeline_config.start_run("analyze", self.conn)
        pipeline_config.finish_run(rid, self.conn, "ok", summary="x")
        self.assertEqual(pipeline_config.reconcile_runs(self.conn), 0)


class TestClassiEvento(unittest.TestCase):
    """La separazione per evento è il cuore: CPL di classi diverse non si sommano."""

    def test_label_da_evento_o_goal(self):
        self.assertEqual(creative_db._event_label(
            {"custom_event_type": "LEAD", "optimization_goal": "OFFSITE_CONVERSIONS"}), "LEAD")
        self.assertEqual(creative_db._event_label(
            {"custom_event_type": "", "optimization_goal": "QUALITY_LEAD"}), "goal:QUALITY_LEAD")
        self.assertEqual(creative_db._event_label(
            {"custom_event_type": None, "optimization_goal": None}), "sconosciuto")

    def test_mappa_classi(self):
        self.assertEqual(creative_db.EVENT_CLASSES["LEAD"], "web")
        self.assertEqual(creative_db.EVENT_CLASSES["goal:QUALITY_LEAD"], "leadform")
        self.assertEqual(creative_db.EVENT_CLASSES["OTHER"], "junk")
        self.assertEqual(creative_db.EVENT_CLASSES["PURCHASE"], "none")


class TestAngleStats(unittest.TestCase):
    def setUp(self):
        self.conn = fresh_db()
        import manus_bridge
        self.mb = manus_bridge

    def tearDown(self):
        self.conn.close()

    def test_junk_escluso_dagli_angoli(self):
        # 200 lead a €1 su evento custom: dominerebbe qualsiasi classifica.
        add_creative(self.conn, "c_junk", angle="anti-newsletter", leads=200, spend=200,
                     event="OTHER", goal="QUALITY_LEAD", adset_id="as_junk")
        stats = self.mb.angle_stats(self.conn)
        self.assertEqual(stats, [], "i lead junk non devono comparire fra gli angoli")

    def test_web_e_leadform_restano_separati(self):
        add_creative(self.conn, "c_web", angle="secchio-bucato", leads=10, spend=600,
                     event="LEAD", goal="OFFSITE_CONVERSIONS", adset_id="as_web")
        add_creative(self.conn, "c_lf", angle="secchio-bucato", leads=60, spend=600,
                     event="goal:QUALITY_LEAD", goal="QUALITY_LEAD", adset_id="as_lf")
        stats = self.mb.angle_stats(self.conn)
        klassi = sorted(s["klass"] for s in stats)
        self.assertEqual(klassi, ["leadform", "web"])
        self.assertEqual(len(stats), 2, "lo stesso angolo in due classi non va sommato")

    def test_flag_enough_segue_la_soglia(self):
        add_creative(self.conn, "c1", angle="revenue-nascosta", leads=49, spend=100,
                     event="LEAD", adset_id="as1")
        self.assertFalse(self.mb.angle_stats(self.conn)[0]["enough"])
        pipeline_config.set_("min_leads_for_verdict", "40")
        self.assertTrue(self.mb.angle_stats(self.conn)[0]["enough"])


class TestGate(unittest.TestCase):
    def setUp(self):
        self.conn = fresh_db()
        import manus_bridge
        self.mb = manus_bridge

    def tearDown(self):
        self.conn.close()

    def test_blocca_sotto_soglia(self):
        add_creative(self.conn, "c1", angle="calcolatore-diagnosi", leads=7, spend=200,
                     event="LEAD", adset_id="as1")
        with self.assertRaises(self.mb.GateBlocked) as cm:
            self.mb.check_gate(self.conn, "calcolatore-diagnosi")
        self.assertIn("7 lead", str(cm.exception))

    def test_passa_sopra_soglia(self):
        add_creative(self.conn, "c1", angle="klaviyo-mal-usato", leads=60, spend=600,
                     event="LEAD", adset_id="as1")
        stats = self.mb.check_gate(self.conn, "klaviyo-mal-usato")
        self.assertTrue(stats["enough"])
        self.assertEqual(stats["leads"], 60)

    def test_angolo_inesistente_bloccato(self):
        with self.assertRaises(self.mb.GateBlocked):
            self.mb.check_gate(self.conn, "angolo-che-non-esiste")

    def test_gate_disattivato_lascia_passare_ma_lo_dichiara(self):
        add_creative(self.conn, "c1", angle="secchio-bucato", leads=2, spend=50,
                     event="LEAD", adset_id="as1")
        pipeline_config.set_("generation_gate", "false")
        stats = self.mb.check_gate(self.conn, "secchio-bucato")
        self.assertTrue(stats.get("gate_bypassed"))
        self.assertFalse(stats["enough"])

    def test_junk_non_apre_il_gate(self):
        """Un angolo con soli lead junk non deve diventare generabile."""
        add_creative(self.conn, "c_junk", angle="anti-newsletter", leads=500, spend=500,
                     event="OTHER", goal="QUALITY_LEAD", adset_id="as_junk")
        with self.assertRaises(self.mb.GateBlocked):
            self.mb.check_gate(self.conn, "anti-newsletter")


class TestParseVariants(unittest.TestCase):
    def setUp(self):
        import manus_bridge
        self.mb = manus_bridge

    def test_json_puro(self):
        v = self.mb.parse_variants('{"variants": [{"headline": "x"}]}')
        self.assertEqual(v[0]["headline"], "x")

    def test_json_in_blocco_markdown(self):
        v = self.mb.parse_variants('```json\n{"variants": [{"headline": "y"}]}\n```')
        self.assertEqual(v[0]["headline"], "y")

    def test_prosa_attorno_al_blocco(self):
        txt = 'Ecco le varianti:\n\n```json\n{"variants": [{"headline": "z"}]}\n```\n\nSpero vada bene.'
        self.assertEqual(self.mb.parse_variants(txt)[0]["headline"], "z")

    def test_virgola_finale_tollerata(self):
        """Manus la produce davvero: buttare una risposta pagata per una virgola
        sarebbe spreco, non rigore."""
        txt = '```json\n{"variants": [{"headline": "x", "cta": "y",}]}\n```'
        self.assertEqual(self.mb.parse_variants(txt)[0]["headline"], "x")

    def test_virgola_finale_su_lista(self):
        txt = '{"variants": [{"headline": "x"},]}'
        self.assertEqual(len(self.mb.parse_variants(txt)), 1)

    def test_senza_json_alza(self):
        with self.assertRaises(ValueError):
            self.mb.parse_variants("mi dispiace, non posso aiutarti")

    def test_messaggio_intermedio_non_e_una_risposta(self):
        with self.assertRaises(ValueError):
            self.mb.parse_variants("Procedo alla creazione delle 5 creative, un attimo.")

    def test_json_senza_chiave_variants_alza(self):
        with self.assertRaises(ValueError):
            self.mb.parse_variants('{"risultati": []}')


class TestVarianti(unittest.TestCase):
    def setUp(self):
        self.conn = fresh_db()
        import manus_bridge
        self.mb = manus_bridge
        add_creative(self.conn, "c1", angle="klaviyo-mal-usato", leads=60, spend=600,
                     event="LEAD", adset_id="as1")

    def tearDown(self):
        self.conn.close()

    def test_save_variants_nasce_proposed(self):
        stats = self.mb.check_gate(self.conn, "klaviyo-mal-usato")
        n = self.mb.save_variants(self.conn, "klaviyo-mal-usato", stats, "c1", "task1",
                                  [{"headline": "A", "rationale": "r", "visual_brief": "v"}])
        self.assertEqual(n, 1)
        row = self.conn.execute("SELECT * FROM variants").fetchone()
        self.assertEqual(row["status"], "proposed")
        self.assertEqual(row["manus_task_id"], "task1")
        self.assertEqual(row["source"], "manus")

    def test_una_variante_si_decide_una_volta_sola(self):
        stats = self.mb.check_gate(self.conn, "klaviyo-mal-usato")
        self.mb.save_variants(self.conn, "klaviyo-mal-usato", stats, "c1", "t", [{"headline": "A"}])
        vid = self.conn.execute("SELECT id FROM variants").fetchone()["id"]
        self.conn.close()

        self.assertEqual(self.mb.decide(vid, "approved", None), 0)
        self.assertEqual(self.mb.decide(vid, "rejected", None), 1, "già decisa: non si ridecide")

        self.conn = creative_db.connect()
        self.assertEqual(self.conn.execute(
            "SELECT status FROM variants WHERE id=?", (vid,)).fetchone()["status"], "approved")

    def test_stato_non_ammesso_rifiutato(self):
        self.assertEqual(self.mb.decide(1, "pubblicata", None), 1)


class TestScadenzaUrl(unittest.TestCase):
    """Gli URL fbcdn sono firmati: senza questo controllo si scaricano 404."""

    def setUp(self):
        import creative_assets
        self.ca = creative_assets

    def _url(self, dt: datetime) -> str:
        return f"https://scontent.fna.fbcdn.net/v/x.jpg?oh=abc&oe={int(dt.timestamp()):X}"

    def test_legge_la_scadenza_esadecimale(self):
        future = datetime.now() + timedelta(days=3)
        got = self.ca.url_expiry(self._url(future))
        self.assertIsNotNone(got)
        self.assertAlmostEqual(got.timestamp(), future.timestamp(), delta=1)

    def test_url_senza_oe(self):
        self.assertIsNone(self.ca.url_expiry("https://esempio.it/x.jpg"))

    def test_oe_malformato_non_esplode(self):
        self.assertIsNone(self.ca.url_expiry("https://x.it/a.jpg?oe=nonesadecimale"))

    def test_url_scaduto_non_viene_scaricato(self):
        past = datetime.now() - timedelta(days=1)
        res = self.ca.download_one("c1", self._url(past))
        self.assertIn("error", res)
        self.assertIn("scaduto", res["error"])


class TestImmaginiVarianti(unittest.TestCase):
    """Il render passa da Manus (skill mailift-ad-creator) che usa GPT Image 2."""

    def setUp(self):
        self.conn = fresh_db()
        import manus_bridge
        import variant_images
        self.vi = variant_images
        self.vi.migrate_images(self.conn)
        add_creative(self.conn, "c1", angle="klaviyo-mal-usato", leads=60, spend=600,
                     event="LEAD", adset_id="as1", asset="data/creative_assets/ref.jpg")
        stats = manus_bridge.check_gate(self.conn, "klaviyo-mal-usato")
        manus_bridge.save_variants(self.conn, "klaviyo-mal-usato", stats, "c1", "t1", [{
            "headline": "Stesso Klaviyo. Risultati diversi.",
            "body": "Corpo della variante.", "cta": "Scopri cosa migliorare",
            "visual_brief": "Laptop con confronto Prima/Dopo",
            "rationale": "cambia solo l'hook",
        }])
        self.v = self.conn.execute("SELECT * FROM variants").fetchone()

    def tearDown(self):
        self.conn.close()

    def test_prompt_contiene_copy_modello_e_brief(self):
        p = self.vi.build_batch_prompt([self.v], "gpt-image-2", has_ref=True)
        self.assertIn("gpt-image-2", p)
        self.assertIn("Stesso Klaviyo. Risultati diversi.", p)
        self.assertIn("Scopri cosa migliorare", p)
        self.assertIn("Laptop con confronto Prima/Dopo", p)

    def test_prompt_dice_di_ereditare_lo_stile_solo_col_riferimento(self):
        con_ref = self.vi.build_batch_prompt([self.v], "gpt-image-2", has_ref=True)
        senza = self.vi.build_batch_prompt([self.v], "gpt-image-2", has_ref=False)
        self.assertIn("Eredita da quella lo stile", con_ref)
        self.assertNotIn("Eredita da quella lo stile", senza)

    def test_modello_immagine_configurabile(self):
        pipeline_config.set_("image_model", "gpt-image-1")
        self.assertEqual(pipeline_config.get("image_model"), "gpt-image-1")
        self.assertIn("gpt-image-1",
                      self.vi.build_batch_prompt([self.v], pipeline_config.get("image_model"), True))

    def test_il_claim_non_viene_troncato(self):
        """Il modello stampa quello che riceve: un claim tagliato a metà frase
        diventa un annuncio con la frase tagliata sopra. Successo reale."""
        lungo = ("La piattaforma può essere la stessa, ma cambia ciò che viene impostato, "
                 "testato e corretto ogni settimana. Compila il modulo per capire dove il "
                 "tuo account sta lasciando opportunità inutilizzate e cosa conviene "
                 "sistemare per primo.")
        self.conn.execute("UPDATE variants SET body=? WHERE id=?", (lungo, self.v["id"]))
        self.conn.commit()
        v = self.conn.execute("SELECT * FROM variants WHERE id=?", (self.v["id"],)).fetchone()
        p = self.vi.build_batch_prompt([v], "gpt-image-2", has_ref=False)
        self.assertIn(lungo, p)
        self.assertGreater(len(lungo), 180, "il caso di test deve superare il vecchio limite")

    def test_batch_chiede_tutte_le_immagini_in_un_messaggio(self):
        """Il punto del batch: una richiesta, N immagini, nomi file espliciti."""
        p = self.vi.build_batch_prompt([self.v, self.v], "gpt-image-2", has_ref=False)
        self.assertIn("Genera 2 immagini", p)
        self.assertIn(f"variante_{self.v['id']}.png", p)
        self.assertEqual(p.count("IMMAGINE "), 2)

    def test_riferimento_assente_se_asset_non_su_disco(self):
        self.assertIsNone(self.vi.reference_asset(self.conn, self.v))

    def test_pick_image_riconosce_solo_immagini(self):
        class A:
            def __init__(s, fn, ct): s.filename, s.content_type, s.url = fn, ct, "u"
        self.assertIsNone(self.vi._pick_image([A("note.txt", "text/plain")]))
        self.assertIsNone(self.vi._pick_image([]))
        self.assertEqual(self.vi._pick_image(
            [A("note.txt", "text/plain"), A("ad.png", "image/png")]).filename, "ad.png")
        # content_type mancante: si guarda l'estensione
        self.assertEqual(self.vi._pick_image([A("ad.jpg", None)]).filename, "ad.jpg")

    def test_niente_immagine_negli_allegati_alza(self):
        with self.assertRaises(RuntimeError) as cm:
            self.vi.save_image(self.conn, self.v["id"], "task1", [], "gpt-image-2")
        self.assertIn("non ha restituito un'immagine", str(cm.exception))

    def test_le_rifiutate_non_si_renderizzano(self):
        import manus_bridge
        manus_bridge.decide(self.v["id"], "rejected", None)
        done, failed = self.vi.render(vid=None, status=None, force=False,
                                      dry_run=True, quiet=True)
        self.assertEqual((done, failed), (0, 0))


class TestEntitaVsVariazione(unittest.TestCase):
    """Andromeda collassa le creative che condividono formato+voce+messaggio:
    il brief deve chiedere entità nuove, non micro-variazioni."""

    def setUp(self):
        self.conn = fresh_db()
        import manus_bridge
        self.mb = manus_bridge
        self.mb.migrate_entities(self.conn)
        add_creative(self.conn, "c1", angle="klaviyo-mal-usato", leads=60, spend=600,
                     event="LEAD", adset_id="as1")
        self.stats = self.mb.check_gate(self.conn, "klaviyo-mal-usato")

    def tearDown(self):
        self.conn.close()

    def test_il_brief_vieta_le_micro_variazioni(self):
        refs = self.mb.reference_creatives(self.conn, "klaviyo-mal-usato", "leadform")
        b = self.mb.build_brief(self.conn, "klaviyo-mal-usato", self.stats, refs, [], 5)
        self.assertIn("NON voglio micro-variazioni", b)
        self.assertIn("FAMIGLIA DI FORMATO DIVERSA", b)
        self.assertIn("format_family", b)

    def test_il_kickoff_spiega_la_regola_madre(self):
        k = self.mb.session_kickoff("mailift-ad-creator")
        self.assertIn("Andromeda", k)
        self.assertIn("STESSA", k)
        for fam in self.mb.FORMAT_FAMILIES:
            self.assertIn(fam, k)

    def test_famiglie_che_vogliono_un_girato_non_sono_renderizzabili(self):
        for fam in ("video-parlato", "ugc", "screen-recording", "carosello"):
            self.assertNotIn(fam, self.mb.RENDERABLE_FAMILIES, fam)
        for fam in ("statica", "native"):
            self.assertIn(fam, self.mb.RENDERABLE_FAMILIES, fam)

    def test_da_produrre_dedotto_dalla_famiglia(self):
        self.mb.save_variants(self.conn, "klaviyo-mal-usato", self.stats, "c1", "t", [
            {"headline": "A", "format_family": "statica"},
            {"headline": "B", "format_family": "ugc"},
        ])
        rows = {r["headline"]: r for r in self.conn.execute("SELECT * FROM variants")}
        self.assertEqual(rows["A"]["da_produrre"], 0, "una statica si genera")
        self.assertEqual(rows["B"]["da_produrre"], 1, "un UGC va girato")

    def test_manus_non_puo_dichiarare_generabile_cio_che_non_lo_e(self):
        """Il vincolo di famiglia è strutturale: un carosello sono N slide, un
        screen-recording è un dato reale. `da_produrre: false` può solo sbagliarsi."""
        self.mb.save_variants(self.conn, "klaviyo-mal-usato", self.stats, "c1", "t", [
            {"headline": "C", "format_family": "screen-recording", "da_produrre": False},
            {"headline": "D", "format_family": "carosello", "da_produrre": False},
        ])
        rows = {r["headline"]: r for r in self.conn.execute("SELECT * FROM variants")}
        self.assertEqual(rows["C"]["da_produrre"], 1)
        self.assertEqual(rows["D"]["da_produrre"], 1)

    def test_il_flag_si_puo_solo_aggiungere(self):
        """Se Manus dice che pure una statica va prodotta, gli si crede."""
        self.mb.save_variants(self.conn, "klaviyo-mal-usato", self.stats, "c1", "t",
                              [{"headline": "E", "format_family": "statica",
                                "da_produrre": True}])
        row = self.conn.execute("SELECT * FROM variants WHERE headline='E'").fetchone()
        self.assertEqual(row["da_produrre"], 1)

    def test_render_salta_quelle_da_produrre(self):
        import variant_images
        variant_images.migrate_images(self.conn)
        self.mb.save_variants(self.conn, "klaviyo-mal-usato", self.stats, "c1", "t",
                              [{"headline": "UGC", "format_family": "ugc"}])
        self.conn.close()
        done, failed = variant_images.render(vid=None, status=None, force=False,
                                             dry_run=True, quiet=True)
        self.conn = creative_db.connect()
        self.assertEqual((done, failed), (0, 0), "un UGC non si disegna con l'AI")


class TestAbbinamentoImmagini(unittest.TestCase):
    """Abbinare l'immagine sbagliata al copy sbagliato è peggio di non averla."""

    def setUp(self):
        import variant_images
        self.vi = variant_images

    class _Img:
        def __init__(self, fn):
            self.filename, self.content_type, self.url = fn, "image/png", "u"

    def _vars(self, *ids):
        return [{"id": i} for i in ids]

    def test_abbina_dal_nome_file(self):
        imgs = [self._Img("variante_7.png"), self._Img("variante_3.png")]
        m = self.vi._match(self._vars(3, 7), imgs)
        self.assertEqual(m[3].filename, "variante_3.png")
        self.assertEqual(m[7].filename, "variante_7.png")

    def test_ripiega_sull_ordine_solo_se_i_conti_tornano(self):
        m = self.vi._match(self._vars(3, 7), [self._Img("a.png"), self._Img("b.png")])
        self.assertEqual(m[3].filename, "a.png")
        self.assertEqual(m[7].filename, "b.png")

    def test_non_indovina_se_i_conti_non_tornano(self):
        m = self.vi._match(self._vars(3, 7), [self._Img("misteriosa.png")])
        self.assertEqual(m, {}, "meglio nessuna immagine che quella sbagliata")

    def test_nomi_parziali_non_confondono(self):
        imgs = [self._Img("variante_10.png"), self._Img("variante_1.png")]
        m = self.vi._match(self._vars(1, 10), imgs)
        self.assertEqual(m[10].filename, "variante_10.png")
        self.assertEqual(m[1].filename, "variante_1.png")


class TestStageAnalyze(unittest.TestCase):
    """analyze non chiama nulla: deve dire la verità sui dati che ci sono."""

    def setUp(self):
        self.conn = fresh_db()
        import pipeline
        self.p = pipeline

    def tearDown(self):
        self.conn.close()

    def test_senza_angoli(self):
        self.assertIn("niente da analizzare", self.p.stage_analyze(self.conn))

    def test_sotto_soglia_dice_che_serve_volume(self):
        add_creative(self.conn, "c1", angle="secchio-bucato", leads=3, spend=90,
                     event="LEAD", adset_id="as1")
        out = self.p.stage_analyze(self.conn)
        self.assertIn("serve più volume", out)

    def test_sopra_soglia_elenca_i_generabili(self):
        add_creative(self.conn, "c1", angle="klaviyo-mal-usato", leads=80, spend=900,
                     event="LEAD", adset_id="as1")
        out = self.p.stage_analyze(self.conn)
        self.assertIn("generabili", out)
        self.assertIn("klaviyo-mal-usato", out)

    def test_generate_senza_angolo_alza(self):
        with self.assertRaises(RuntimeError):
            self.p.stage_generate(self.conn, angle=None)


if __name__ == "__main__":
    unittest.main(verbosity=2)
