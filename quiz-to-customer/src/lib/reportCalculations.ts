// Benchmark per settore - dati di riferimento per email marketing e-commerce
export const sectorBenchmarks: Record<string, {
  emailShare: number;      // % benchmark fatturato da email
  revenuePerSub: number;   // €/subscriber benchmark
  openRate: number;        // % open rate medio
  clickRate: number;       // % click rate medio
  label: string;
}> = {
  beauty: { emailShare: 30, revenuePerSub: 2.5, openRate: 22, clickRate: 3.2, label: 'Beauty & Personal Care' },
  fashion: { emailShare: 28, revenuePerSub: 2.0, openRate: 18, clickRate: 2.8, label: 'Abbigliamento & Accessori' },
  food: { emailShare: 18, revenuePerSub: 1.2, openRate: 20, clickRate: 2.5, label: 'Food & Beverage' },
  digital: { emailShare: 40, revenuePerSub: 5.0, openRate: 25, clickRate: 4.0, label: 'Prodotti Digitali' },
  jewelry: { emailShare: 25, revenuePerSub: 3.0, openRate: 20, clickRate: 2.5, label: 'Gioielli' },
  home: { emailShare: 22, revenuePerSub: 1.8, openRate: 19, clickRate: 2.6, label: 'Casa & Arredamento' },
  health: { emailShare: 32, revenuePerSub: 2.8, openRate: 24, clickRate: 3.5, label: 'Salute & Integrazione' },
  sport: { emailShare: 24, revenuePerSub: 2.2, openRate: 20, clickRate: 2.8, label: 'Sport & Outdoor' },
  vino: { emailShare: 26, revenuePerSub: 2.6, openRate: 22, clickRate: 3.0, label: 'Vino & Spirits' },
  other: { emailShare: 25, revenuePerSub: 2.0, openRate: 20, clickRate: 2.8, label: 'Altro Settore' }
};

// Impatto dei flussi automatici sul fatturato email
export const flowImpact: Record<string, {
  impactPercent: number;
  priority: 1 | 2 | 3;
  label: string;
  description: string;
  implementationTime: string;
}> = {
  welcome: { 
    impactPercent: 8, priority: 1, 
    label: 'Welcome Flow',
    description: 'Primo contatto con nuovi iscritti, fondamentale per engagement',
    implementationTime: '1-2 giorni'
  },
  cart_recovery: { 
    impactPercent: 15, priority: 1, 
    label: 'Recupero Carrello',
    description: 'Recupera vendite perse, ROI immediato e misurabile',
    implementationTime: '2-3 giorni'
  },
  checkout_recovery: { 
    impactPercent: 10, priority: 1, 
    label: 'Recupero Checkout',
    description: 'Utenti vicini all\'acquisto, altissima conversione',
    implementationTime: '2-3 giorni'
  },
  browse_abandonment: { 
    impactPercent: 5, priority: 2, 
    label: 'Browse Abandonment',
    description: 'Riattiva chi ha mostrato interesse ma non ha agito',
    implementationTime: '3-4 giorni'
  },
  upsell: { 
    impactPercent: 7, priority: 2, 
    label: 'Post-Purchase & Upsell',
    description: 'Aumenta LTV con cross-sell e upsell mirati',
    implementationTime: '3-5 giorni'
  },
  winback: { 
    impactPercent: 4, priority: 2, 
    label: 'Winback',
    description: 'Riattiva clienti dormienti prima che si perdano',
    implementationTime: '2-3 giorni'
  },
  sunset: { 
    impactPercent: 2, priority: 3, 
    label: 'Sunset Flow',
    description: 'Pulisce la lista e migliora deliverability',
    implementationTime: '1-2 giorni'
  }
};

// AOV stimato per settore (benchmark)
export const sectorAOV: Record<string, number> = {
  beauty: 55,
  fashion: 80,
  food: 45,
  digital: 35,
  jewelry: 150,
  home: 90,
  health: 50,
  sport: 75,
  vino: 60,
  other: 65
};

// Conversione frequenza email → invii per mese
export const parseEmailFrequency = (freq: string): number => {
  const freqMap: Record<string, number> = {
    'none': 0,
    '1-2': 5,
    '3-4': 14,
    '5-7': 24,
    '7+': 30,
    'daily+': 30,
  };
  return freqMap[freq] ?? 5;
};

// Parse dei valori dai range
export const parseRevenueRange = (range: string): number => {
  const rangeMap: Record<string, number> = {
    // Fasce correnti (soglia di qualifica a 15k dal 01/08/2026)
    'under-15k': 10000,
    '15-25k': 20000,
    '25-50k': 37500,
    '50-100k': 75000,
    '100-300k': 200000,
    '300k+': 400000,
    // Backward compat: slug dei lead raccolti prima del 01/08/2026
    'under-10k': 7500,
    '10-25k': 17500,
    '100-200k': 150000,
    '200k+': 250000,
  };
  return rangeMap[range] || 37500;
};

export const parseEmailPercentage = (range: string): number => {
  const rangeMap: Record<string, number> = {
    'dont-know': 5,
    '0-10': 5,
    '10-20': 15,
    '20-30': 25,
    '30-40': 35,
    'over-40': 45,
    // Backward compat
    '40-60': 50,
    '60+': 65,
  };
  return rangeMap[range] || 10;
};

export const parseListSize = (range: string): number => {
  const rangeMap: Record<string, number> = {
    'under-1k': 500,
    '1-5k': 3000,
    '5-10k': 7500,
    '10-30k': 20000,
    '30-50k': 40000,
    '50k+': 75000,
    // Backward compat
    '100-1k': 500,
    '3-10k': 6500,
  };
  return rangeMap[range] || 3000;
};

export interface AdvancedReport {
  currentEmailRevenue: number;
  currentEmailPercent: number;
  currentRevenuePerSub: number;
  monthlyRevenue: number;
  listSize: number;
  sectorBenchmark: typeof sectorBenchmarks[string];
  benchmarkEmailRevenue: number;
  benchmarkRevenuePerSub: number;
  revenueGap: number;
  revenueGapPercent: number;
  revenuePerSubGap: number;
  /** Gap operativo bottom-up: flussi mancanti + frequenza sotto-ottimale */
  frequencyGap: number;
  operationalGap: number;
  /** max(revenueGap, operationalGap) — il numero mostrato in hero e scenari */
  recoverablePotential: number;
  /** Quale via domina: 'benchmark' = sotto benchmark %, 'operational' = sopra benchmark ma leve spente */
  potentialMode: 'benchmark' | 'operational';
  activeFlowsCount: number;
  totalFlowsCount: number;
  automationCoverage: number;
  automationRating: 'A' | 'B' | 'C' | 'D';
  missingFlows: Array<{
    key: string;
    label: string;
    impactPercent: number;
    impactValue: number;
    priority: number;
    description: string;
    implementationTime: string;
  }>;
  totalFlowGap: number;
  scenarios: {
    conservative: { growthPercent: number; value: number; description: string };
    moderate: { growthPercent: number; value: number; description: string };
    aggressive: { growthPercent: number; value: number; description: string };
  };
  topActions: Array<{
    action: string;
    impact: number;
    difficulty: 'Bassa' | 'Media' | 'Alta';
    timeframe: string;
    roi: string;
  }>;
  strategicAnalysis: {
    currentSituation: string;
    desiredSituation: string;
    potentialObstacles: string[];
  };
  emailHealthScore: number;
  yearlyPotential: number;
  listForecast: {
    listSize: number;
    sendsPerMonth: number;
    sectorAOV: number;
    isCustomAov: boolean;
    current: { sends: number; newsletterRevenue: number; automationRevenue: number; total: number };
    optimized: { sends: number; newsletterRevenue: number; automationRevenue: number; total: number };
    benchmark: { sends: number; newsletterRevenue: number; automationRevenue: number; total: number };
  };
  popupData?: {
    hasPopup: boolean;
    conversionRate: number;
    monthlyVisitors: number;
    newSubscribersPerMonth: number;
    projectedListSize6m: number;
    projectedListSize12m: number;
    projectedRevenue12m: number;
    monthlyListGrowthRate: number;
    revenueWelcome12m: number;
    revenueRecovery12m: number;
    revenueAutomation12m: number;
  };
}

// Direct-values version for admin mode
export const calculateAdvancedReportFromValues = (
  sector: string,
  monthlyRevenue: number,
  currentEmailPercent: number,
  listSize: number,
  activeFlows: string[],
  customSectorLabel?: string,
  emailFrequency?: string,
  customAOV?: number,
  scenarioOverrides?: { conservative: number; moderate: number; aggressive: number },
  popupParams?: {
    hasPopup: boolean;
    conversionRate: number;
    monthlyVisitors: number;
    monthlyListGrowthRate: number;
  }
): AdvancedReport => {
  return _calculateReport(sector, monthlyRevenue, currentEmailPercent, listSize, activeFlows, customSectorLabel, emailFrequency, customAOV, scenarioOverrides, popupParams);
};

export const calculateAdvancedReport = (
  sector: string,
  monthlyRevenueRange: string,
  emailPercentRange: string,
  listSizeRange: string,
  activeFlows: string[],
  customSectorLabel?: string,
  emailFrequency?: string
): AdvancedReport => {
  const monthlyRevenue = parseRevenueRange(monthlyRevenueRange);
  const currentEmailPercent = parseEmailPercentage(emailPercentRange);
  const listSize = parseListSize(listSizeRange);
  return _calculateReport(sector, monthlyRevenue, currentEmailPercent, listSize, activeFlows, customSectorLabel, emailFrequency, undefined, undefined, undefined);
};

const _calculateReport = (
  sector: string,
  monthlyRevenue: number,
  currentEmailPercent: number,
  listSize: number,
  activeFlows: string[],
  customSectorLabel?: string,
  emailFrequency?: string,
  customAOV?: number,
  scenarioOverrides?: { conservative: number; moderate: number; aggressive: number },
  popupParams?: {
    hasPopup: boolean;
    conversionRate: number;
    monthlyVisitors: number;
    monthlyListGrowthRate: number;
  }
): AdvancedReport => {
  const baseBenchmark = sectorBenchmarks[sector] || sectorBenchmarks.other;
  const sectorBenchmark = sector === 'other' && customSectorLabel 
    ? { ...baseBenchmark, label: customSectorLabel }
    : baseBenchmark;
  
  const currentEmailRevenue = monthlyRevenue * (currentEmailPercent / 100);
  const currentRevenuePerSub = listSize > 0 ? currentEmailRevenue / listSize : 0;

  // Benchmark coerente col settore (sectorBenchmarks.emailShare), non un 35% flat:
  // lo stesso valore alimenta hero, gauge, score e PDF — un solo modello sorgente.
  const benchmarkPercent = sectorBenchmark.emailShare;
  const benchmarkEmailRevenue = monthlyRevenue * (benchmarkPercent / 100);
  const benchmarkRevenuePerSub = sectorBenchmark.revenuePerSub;
  
  const revenueGap = Math.max(0, benchmarkEmailRevenue - currentEmailRevenue);
  const revenueGapPercent = currentEmailRevenue > 0 
    ? ((benchmarkEmailRevenue - currentEmailRevenue) / currentEmailRevenue) * 100 
    : 100;
  const revenuePerSubGap = benchmarkRevenuePerSub - currentRevenuePerSub;
  
  const allFlows = Object.keys(flowImpact);
  const activeFlowsFiltered = activeFlows.filter(f => f !== 'none' && allFlows.includes(f));
  const activeFlowsCount = activeFlowsFiltered.length;
  const totalFlowsCount = allFlows.length;
  const automationCoverage = (activeFlowsCount / totalFlowsCount) * 100;
  
  let automationRating: 'A' | 'B' | 'C' | 'D';
  if (automationCoverage >= 80) automationRating = 'A';
  else if (automationCoverage >= 60) automationRating = 'B';
  else if (automationCoverage >= 40) automationRating = 'C';
  else automationRating = 'D';
  
  // Base per l'impatto dei flussi mancanti: per chi è SOPRA il benchmark di %
  // il suo fatturato email reale è la base giusta (il benchmark sottostimerebbe).
  const flowBase = Math.max(currentEmailRevenue, benchmarkEmailRevenue);
  const missingFlows = allFlows
    .filter(flow => !activeFlowsFiltered.includes(flow))
    .map(key => {
      const flow = flowImpact[key];
      const impactValue = flowBase * (flow.impactPercent / 100);
      return {
        key, label: flow.label, impactPercent: flow.impactPercent,
        impactValue, priority: flow.priority,
        description: flow.description, implementationTime: flow.implementationTime
      };
    })
    .sort((a, b) => b.impactValue - a.impactValue);
  
  const totalFlowGap = missingFlows.reduce((sum, f) => sum + f.impactValue, 0);

  // ── List Forecast (calcolato qui perché alimenta il gap di frequenza) ──
  const aov = customAOV ?? sectorAOV[sector] ?? sectorAOV.other;
  const sendsPerMonth = parseEmailFrequency(emailFrequency || 'none');

  const getAutomationCR = (count: number): number => {
    if (count === 0) return 0;
    if (count <= 2) return 0.003;
    if (count <= 4) return 0.005;
    if (count <= 6) return 0.007;
    return 0.01;
  };
  const automationCR = getAutomationCR(activeFlowsCount);
  const REACH_RATE = 0.30;

  const calcScenario = (sends: number) => {
    const newsletterRevenue = aov * (listSize * REACH_RATE * sends * 0.002);
    const automationRevenue = aov * (listSize * automationCR);
    return { sends, newsletterRevenue, automationRevenue, total: newsletterRevenue + automationRevenue };
  };

  const optimizedSends = Math.max(12, Math.round(sendsPerMonth * 2.5));
  const benchmarkSends = 20;

  const listForecast = {
    listSize, sendsPerMonth, sectorAOV: aov, isCustomAov: customAOV !== undefined,
    current: calcScenario(sendsPerMonth),
    optimized: calcScenario(optimizedSends),
    benchmark: calcScenario(benchmarkSends)
  };

  // ── Potenziale a due vie ──────────────────────────────────────────────
  // Via 1 (top-down): gap vs benchmark di settore sulla % da email.
  // Via 2 (bottom-up): gap operativo = flussi mancanti + frequenza sotto-ottimale.
  // Un prospect sopra benchmark (es. vino al 40%) ma con 2 invii/sett e zero
  // segmentazione ha via 1 = 0 ma via 2 alta: il potenziale è il MAX delle due
  // (non la somma: il gap benchmark è in gran parte spiegato dalle stesse leve).
  const frequencyGap = Math.max(0, listForecast.optimized.total - listForecast.current.total);
  const operationalGap = totalFlowGap + frequencyGap;
  const recoverablePotential = Math.max(revenueGap, operationalGap);
  const potentialMode: 'benchmark' | 'operational' = revenueGap >= operationalGap ? 'benchmark' : 'operational';

  // Scenari ancorati al potenziale recuperabile, così il "potenziale annuo"
  // coincide sempre con il numero in hero. Override admin = % sul fatturato totale.
  const mkScenario = (pctOverride: number | undefined, gapShare: number, label: string) => {
    const value = pctOverride !== undefined
      ? monthlyRevenue * (pctOverride / 100)
      : recoverablePotential * gapShare;
    const growthPercent = monthlyRevenue > 0 ? Math.round((value / monthlyRevenue) * 100) : 0;
    return {
      growthPercent,
      value,
      description: pctOverride !== undefined
        ? `Crescita del ${growthPercent}% sul fatturato e-commerce totale`
        : `${label} (+${growthPercent}% sul fatturato totale)`
    };
  };

  const scenarios = {
    conservative: mkScenario(scenarioOverrides?.conservative, 0.5, 'Recupero del 50% del potenziale identificato'),
    moderate: mkScenario(scenarioOverrides?.moderate, 1.0, 'Recupero completo del potenziale identificato'),
    aggressive: mkScenario(scenarioOverrides?.aggressive, 1.3, 'Oltre il potenziale — fascia top performer'),
  };
  
  const topActions: AdvancedReport['topActions'] = [];
  if (missingFlows.length > 0) {
    const topFlow = missingFlows[0];
    topActions.push({
      action: `Implementa ${topFlow.label}`,
      impact: topFlow.impactValue,
      difficulty: topFlow.priority === 1 ? 'Media' : topFlow.priority === 2 ? 'Media' : 'Bassa',
      timeframe: topFlow.implementationTime,
      roi: `+€${Math.round(topFlow.impactValue).toLocaleString()}/mese`
    });
  }
  if (missingFlows.length > 1) {
    const f = missingFlows[1];
    topActions.push({ action: `Attiva ${f.label}`, impact: f.impactValue, difficulty: 'Media', timeframe: f.implementationTime, roi: `+€${Math.round(f.impactValue).toLocaleString()}/mese` });
  } else {
    topActions.push({ action: 'Ottimizza frequenza invio campagne', impact: currentEmailRevenue * 0.1, difficulty: 'Bassa', timeframe: '1 settimana', roi: `+€${Math.round(currentEmailRevenue * 0.1).toLocaleString()}/mese` });
  }
  if (missingFlows.length > 2) {
    const f = missingFlows[2];
    topActions.push({ action: `Configura ${f.label}`, impact: f.impactValue, difficulty: 'Media', timeframe: f.implementationTime, roi: `+€${Math.round(f.impactValue).toLocaleString()}/mese` });
  } else {
    topActions.push({ action: 'Implementa segmentazione RFM avanzata', impact: currentEmailRevenue * 0.08, difficulty: 'Alta', timeframe: '2-3 settimane', roi: `+€${Math.round(currentEmailRevenue * 0.08).toLocaleString()}/mese` });
  }
  
  const percentScore = Math.min(100, (currentEmailPercent / sectorBenchmark.emailShare) * 100);
  const automationScore = automationCoverage;
  const emailHealthScore = Math.round((percentScore * 0.6) + (automationScore * 0.4));
  const yearlyPotential = scenarios.moderate.value * 12;
  
  const formatCurrencyInternal = (value: number) => `€${Math.round(value).toLocaleString('it-IT')}`;
  const performanceLevel = emailHealthScore >= 60 ? 'discreta' : emailHealthScore >= 40 ? 'sotto le aspettative' : 'critica';
  
  const currentSituation = `Il tuo e-commerce nel settore ${sectorBenchmark.label} mostra una performance email ${performanceLevel}. Attualmente generi il ${currentEmailPercent}% del fatturato mensile dall'email marketing (${formatCurrencyInternal(currentEmailRevenue)}/mese), contro un benchmark di settore del ${benchmarkPercent}%. ${
    automationRating === 'D' || automationRating === 'C'
      ? `Con sole ${activeFlowsCount} automazioni attive su ${totalFlowsCount} disponibili (rating ${automationRating}), stai lasciando sul tavolo opportunità di vendita automatizzate per circa ${formatCurrencyInternal(totalFlowGap)}/mese.` 
      : `Hai una buona base di ${activeFlowsCount} automazioni attive, ma c'è ancora margine per ottimizzare ulteriormente e raggiungere il benchmark di settore.`
  }`;
  
  const desiredSituation = potentialMode === 'benchmark'
    ? `Allineandoti al benchmark del settore ${sectorBenchmark.label}, potresti generare ${formatCurrencyInternal(benchmarkEmailRevenue)}/mese dall'email marketing, con un incremento di ${formatCurrencyInternal(recoverablePotential)}/mese rispetto ad oggi. Un sistema completo di automazioni trasformerebbe l'email nel tuo canale più profittevole, con un ROI medio di 35-42x sull'investimento. Questo significa ${formatCurrencyInternal(yearlyPotential)}/anno di fatturato aggiuntivo senza aumentare il budget pubblicitario.`
    : `La tua % da email è già sopra il benchmark di settore: il canale per te funziona, e proprio per questo ogni leva non attivata pesa di più. Portando frequenza e automazioni a regime potresti aggiungere ${formatCurrencyInternal(recoverablePotential)}/mese sul canale che hai già dimostrato essere il tuo migliore. Questo significa ${formatCurrencyInternal(yearlyPotential)}/anno di fatturato aggiuntivo senza aumentare il budget pubblicitario.`;
  
  const potentialObstacles: string[] = [];
  potentialObstacles.push("Mancanza di tempo e risorse interne dedicate all'email marketing");
  if (automationRating === 'C' || automationRating === 'D') potentialObstacles.push("Competenze tecniche limitate per implementare automazioni avanzate");
  if (activeFlowsCount < 3) potentialObstacles.push("Assenza di strategia strutturata per le automazioni email");
  if (currentEmailPercent < 15) potentialObstacles.push("Lista email sottosviluppata o non adeguatamente segmentata");
  potentialObstacles.push("Difficoltà nel misurare e attribuire correttamente il ROI dell'email");
  
  const strategicAnalysis = { currentSituation, desiredSituation, potentialObstacles: potentialObstacles.slice(0, 4) };

  // Popup data
  let popupData: AdvancedReport['popupData'] = undefined;
  if (popupParams && popupParams.hasPopup) {
    const cr = popupParams.conversionRate / 100;
    const growthRate = popupParams.monthlyListGrowthRate / 100;
    const fromVisitors = Math.round(popupParams.monthlyVisitors * cr);
    const fromGrowthRate = Math.round(listSize * growthRate);
    const newSubscribersPerMonth = cr > 0 ? fromVisitors : fromGrowthRate;
    const projectedListSize6m = Math.round(listSize * Math.pow(1 + growthRate, 6));
    const projectedListSize12m = Math.round(listSize * Math.pow(1 + growthRate, 12));
    const revenueWelcome12m = Math.round(newSubscribersPerMonth * aov * 0.05 * 12);
    const revenueRecovery12m = Math.round(newSubscribersPerMonth * aov * 0.03 * 12);
    const revenueAutomation12m = Math.round(newSubscribersPerMonth * aov * automationCR * 12);
    const projectedRevenue12m = revenueWelcome12m + revenueRecovery12m + revenueAutomation12m;
    popupData = {
      hasPopup: true, conversionRate: popupParams.conversionRate,
      monthlyVisitors: popupParams.monthlyVisitors, newSubscribersPerMonth,
      projectedListSize6m, projectedListSize12m, projectedRevenue12m,
      monthlyListGrowthRate: popupParams.monthlyListGrowthRate,
      revenueWelcome12m, revenueRecovery12m, revenueAutomation12m,
    };
  } else if (popupParams && !popupParams.hasPopup) {
    popupData = {
      hasPopup: false, conversionRate: 0, monthlyVisitors: 0,
      newSubscribersPerMonth: 0, projectedListSize6m: listSize,
      projectedListSize12m: listSize, projectedRevenue12m: 0,
      monthlyListGrowthRate: 0, revenueWelcome12m: 0,
      revenueRecovery12m: 0, revenueAutomation12m: 0,
    };
  }

  return {
    currentEmailRevenue, currentEmailPercent, currentRevenuePerSub,
    monthlyRevenue, listSize, sectorBenchmark, benchmarkEmailRevenue,
    benchmarkRevenuePerSub, revenueGap, revenueGapPercent, revenuePerSubGap,
    frequencyGap, operationalGap, recoverablePotential, potentialMode,
    activeFlowsCount, totalFlowsCount, automationCoverage, automationRating,
    missingFlows, totalFlowGap, scenarios, topActions, strategicAnalysis,
    emailHealthScore, yearlyPotential, listForecast, popupData,
  };
};
