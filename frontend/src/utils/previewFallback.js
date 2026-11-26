// Clearly labeled UI preview sample records, used ONLY when the user explicitly
// activates UI Preview Mode while the FastAPI/MySQL backend is offline.

const todayIso = new Date().toISOString().slice(0, 10);
const addDaysIso = (days) => {
  const d = new Date();
  d.setDate(d.getDate() + days);
  return d.toISOString().slice(0, 10);
};

export const PREVIEW_CROPS_CATALOGUE = [
  {
    id: 1,
    slug: 'paddy-samba-masuri',
    name_en: 'Paddy (Rice)',
    name_te: 'వరి (సాంబ మసూరి)',
    scientific_name: 'Oryza sativa',
    category: 'Cereals',
    default_season: 'kharif',
    description_en: 'High-yielding Kharif and Rabi staple grain suited for irrigated basins.',
    description_te: 'ఖరీఫ్ మరియు రబీ సీజన్లలో సాగు చేసే ప్రధాన ఆహార పంట.',
    is_active: true,
    templates: [
      {
        id: 1,
        crop_id: 1,
        name_en: 'BPT-5204 Samba Masuri (135 Days)',
        name_te: 'BPT-5204 సాంబ మసూరి (135 రోజులు)',
        variety: 'BPT-5204',
        region: 'Telangana & Coastal AP',
        season: 'kharif',
        duration_days: 135,
        water_requirement: 'High (Standing 2-5cm)',
        soil_preference: 'Clay Loam / Alluvial',
        is_default: true,
        stages: [
          { id: 1, template_id: 1, stage_order: 1, name_en: 'Nursery & Transplanting', name_te: 'నారుమడి మరియు నాట్లు', start_day: 0, end_day: 25, tasks: [] },
          { id: 2, template_id: 1, stage_order: 2, name_en: 'Active Tillering', name_te: 'పిలకలు పెట్టే దశ', start_day: 26, end_day: 55, tasks: [] },
          { id: 3, template_id: 1, stage_order: 3, name_en: 'Panicle Initiation & Flowering', name_te: 'పొట్ట మరియు పూత దశ', start_day: 56, end_day: 95, tasks: [] },
          { id: 4, template_id: 1, stage_order: 4, name_en: 'Grain Filling & Harvest', name_te: 'గింజ మరియు కోత దశ', start_day: 96, end_day: 135, tasks: [] },
        ],
        risk_windows: [
          {
            id: 1,
            template_id: 1,
            pest_or_disease_en: 'Yellow Stem Borer',
            pest_or_disease_te: 'కాండం తొలుచు పురుగు',
            start_day: 25,
            end_day: 65,
            severity: 'high',
            symptoms_en: 'Dead hearts in vegetative stage; white ears at panicle emergence.',
            symptoms_te: 'పిలక దశలో మొవ్వు ఎండిపోవడం.',
            mitigation_en: 'Install 4 pheromone traps/acre and avoid excessive nitrogen.',
            mitigation_te: 'ఎకరాకు 4 లింగాకర్షక బుట్టలు అమర్చండి.',
          },
        ],
      },
    ],
  },
  {
    id: 2,
    slug: 'cotton-bt',
    name_en: 'Cotton',
    name_te: 'పత్తి',
    scientific_name: 'Gossypium hirsutum',
    category: 'Commercial Crops',
    default_season: 'kharif',
    description_en: 'Rainfed and irrigated black-soil fiber crop across Telangana and AP.',
    description_te: 'నల్లరేగడి నేలల్లో సాగు చేసే ప్రధాన వాణిజ్య పంట.',
    is_active: true,
    templates: [
      {
        id: 2,
        crop_id: 2,
        name_en: 'BG-II Hybrid Cotton (160 Days)',
        name_te: 'BG-II హైబ్రిడ్ పత్తి (160 రోజులు)',
        variety: 'BG-II',
        region: 'Deccan Black Soil',
        season: 'kharif',
        duration_days: 160,
        water_requirement: 'Moderate',
        soil_preference: 'Deep Black Cotton Soil',
        is_default: true,
        stages: [
          { id: 5, template_id: 2, stage_order: 1, name_en: 'Sowing & Emergence', name_te: 'విత్తడం మరియు మొలక దశ', start_day: 0, end_day: 25, tasks: [] },
          { id: 6, template_id: 2, stage_order: 2, name_en: 'Square & Flowering', name_te: 'గూడ మరియు పూత దశ', start_day: 26, end_day: 85, tasks: [] },
          { id: 7, template_id: 2, stage_order: 3, name_en: 'Boll Picking', name_te: 'పత్తి తీత', start_day: 86, end_day: 160, tasks: [] },
        ],
        risk_windows: [
          {
            id: 2,
            template_id: 2,
            pest_or_disease_en: 'Pink Bollworm',
            pest_or_disease_te: 'గులాబీ రంగు కాయ తొలుచు పురుగు',
            start_day: 60,
            end_day: 140,
            severity: 'high',
            symptoms_en: 'Rosette flowers and stained lint inside green bolls.',
            symptoms_te: 'గులాబీ పూల ఆకారం.',
            mitigation_en: 'Use pheromone traps and destroy rosette flowers.',
            mitigation_te: 'లింగాకర్షక బుట్టలు వాడాలి.',
          },
        ],
      },
    ],
  },
];

export const PREVIEW_FARMER_CROPS = [
  {
    id: 1,
    farmer_id: 101,
    crop_id: 1,
    template_id: 1,
    crop_name_en: 'Paddy (Rice)',
    crop_name_te: 'వరి (సాంబ మసూరి)',
    template_name_en: 'BPT-5204 Samba Masuri (135 Days)',
    template_name_te: 'BPT-5204 సాంబ మసూరి (135 రోజులు)',
    plot_name: 'East Canal Plot',
    area_acres: '3.50',
    sowing_date: addDaysIso(-35),
    expected_harvest_date: addDaysIso(100),
    status: 'active',
    notes: 'Canal irrigation block B',
    days_elapsed: 35,
    total_duration_days: 135,
    progress_percent: 26,
    current_stage_en: 'Active Tillering',
    current_stage_te: 'పిలకలు పెట్టే దశ',
    completed_tasks: 2,
    total_tasks: 5,
    active_risks: PREVIEW_CROPS_CATALOGUE[0].templates[0].risk_windows,
    stages: PREVIEW_CROPS_CATALOGUE[0].templates[0].stages,
    tasks: [
      {
        id: 11,
        farmer_crop_id: 1,
        stage_name_en: 'Nursery & Transplanting',
        stage_name_te: 'నారుమడి మరియు నాట్లు',
        title_en: 'Carbendazim seed treatment & nursery sowing',
        title_te: 'విత్తన శుద్ధి మరియు నారుమడి విత్తడం',
        instructions_en: 'Treat 25 kg seed/acre with Carbendazim 2g/kg seed.',
        instructions_te: 'ఎకరాకు 25 కిలోల విత్తనాలను శుద్ధి చేయాలి.',
        category: 'sowing',
        scheduled_date: addDaysIso(-34),
        reminder_date: addDaysIso(-35),
        status: 'completed',
      },
      {
        id: 12,
        farmer_crop_id: 1,
        stage_name_en: 'Active Tillering',
        stage_name_te: 'పిలకలు పెట్టే దశ',
        title_en: 'First Urea top dressing & weed control',
        title_te: 'మొదటి యూరియా మరియు కలుపు నివారణ',
        instructions_en: 'Apply 35 kg Urea/acre and maintain 2-3 cm water level.',
        instructions_te: 'ఎకరాకు 35 కిలోల యూరియా వేయాలి.',
        category: 'fertilizer',
        scheduled_date: todayIso,
        reminder_date: addDaysIso(-1),
        status: 'pending',
      },
      {
        id: 13,
        farmer_crop_id: 1,
        stage_name_en: 'Active Tillering',
        stage_name_te: 'పిలకలు పెట్టే దశ',
        title_en: 'Alternate wetting & drying irrigation cycle',
        title_te: 'నీటి తడి మరియు ఆరబెట్టే విధానం',
        instructions_en: 'Irrigate when hairline cracks appear.',
        instructions_te: 'వేర్లు బలంగా పెరగడానికి నీటిని నియంత్రించాలి.',
        category: 'irrigation',
        scheduled_date: addDaysIso(4),
        reminder_date: addDaysIso(3),
        status: 'pending',
      },
    ],
  },
];

export const PREVIEW_MARKETS = [
  { id: 1, market_code: 'TS-WGL-01', name_en: 'Warangal (Enumamula) Mandi', name_te: 'వరంగల్ (ఎనుమాముల) మార్కెట్', state: 'Telangana', district: 'Warangal', is_active: true },
  { id: 2, market_code: 'TS-KHM-01', name_en: 'Khammam Agricultural Market', name_te: 'ఖమ్మం వ్యవసాయ మార్కెట్', state: 'Telangana', district: 'Khammam', is_active: true },
  { id: 3, market_code: 'AP-GNT-01', name_en: 'Guntur Mirchi Yard', name_te: 'గుంటూరు మిర్చి యార్డ్', state: 'Andhra Pradesh', district: 'Guntur', is_active: true },
];

export const PREVIEW_COMMODITIES = [
  { id: 1, commodity_code: 'PADDY-BPT', name_en: 'Paddy (Samba Masuri)', name_te: 'వరి (సాంబ మసూరి)', variety: 'Grade A', unit: 'Quintal' },
  { id: 2, commodity_code: 'COTTON-LONG', name_en: 'Cotton (Long Staple)', name_te: 'పత్తి (లాంగ్ స్టేపుల్)', variety: 'BG-II', unit: 'Quintal' },
  { id: 3, commodity_code: 'CHILLI-TEJA', name_en: 'Dry Chilli (Teja)', name_te: 'ఎండు మిరప (తేజ)', variety: 'Teja S17', unit: 'Quintal' },
];

export const PREVIEW_PRICES = [
  { id: 1, market_id: 1, market_name_en: 'Warangal (Enumamula) Mandi', market_name_te: 'వరంగల్ మార్కెట్', state: 'Telangana', district: 'Warangal', commodity_id: 1, commodity_name_en: 'Paddy (Samba Masuri)', commodity_name_te: 'వరి', unit: 'Quintal', arrival_date: todayIso, min_price: '2260.00', max_price: '2480.00', modal_price: '2380.00', source_name: 'AgriSathi Demo Dataset', is_demo_data: true },
  { id: 2, market_id: 2, market_name_en: 'Khammam Agricultural Market', market_name_te: 'ఖమ్మం మార్కెట్', state: 'Telangana', district: 'Khammam', commodity_id: 1, commodity_name_en: 'Paddy (Samba Masuri)', commodity_name_te: 'వరి', unit: 'Quintal', arrival_date: todayIso, min_price: '2290.00', max_price: '2510.00', modal_price: '2415.00', source_name: 'AgriSathi Demo Dataset', is_demo_data: true },
  { id: 3, market_id: 1, market_name_en: 'Warangal (Enumamula) Mandi', market_name_te: 'వరంగల్ మార్కెట్', state: 'Telangana', district: 'Warangal', commodity_id: 2, commodity_name_en: 'Cotton (Long Staple)', commodity_name_te: 'పత్తి', unit: 'Quintal', arrival_date: todayIso, min_price: '6950.00', max_price: '7480.00', modal_price: '7220.00', source_name: 'AgriSathi Demo Dataset', is_demo_data: true },
  { id: 4, market_id: 3, market_name_en: 'Guntur Mirchi Yard', market_name_te: 'గుంటూరు మిర్చి యార్డ్', state: 'Andhra Pradesh', district: 'Guntur', commodity_id: 3, commodity_name_en: 'Dry Chilli (Teja)', commodity_name_te: 'ఎండు మిరప', unit: 'Quintal', arrival_date: todayIso, min_price: '17200.00', max_price: '20400.00', modal_price: '18900.00', source_name: 'AgriSathi Demo Dataset', is_demo_data: true },
];

export const PREVIEW_SCHEMES = [
  {
    id: 1,
    scheme_code: 'DEMO-PM-KISAN',
    title_en: 'PM-KISAN Income Support (Demo Reference)',
    title_te: 'పీఎం-కిసాన్ ఆదాయ సహాయ పథకం (డెమో)',
    scope: 'central',
    state: null,
    department_en: 'Ministry of Agriculture & Farmers Welfare',
    summary_en: 'Sample reference record illustrating direct income support installments for eligible landholding farmer families.',
    summary_te: 'అర్హులైన రైతు కుటుంబాలకు ఆర్థిక సహాయాన్ని వివరించే నమూనా సమాచారం.',
    benefit_amount_desc: 'Rs. 6,000 / year (Illustrative Demo Reference)',
    required_documents_en: 'Aadhaar Card, Pattadar Passbook, Bank Passbook linked to Aadhaar.',
    required_documents_te: 'ఆధార్ కార్డు, పట్టాదార్ పాస్‌బుక్, బ్యాంకు ఖాతా.',
    application_instructions_en: 'Visit official PM-KISAN portal or nearest CSC for e-KYC.',
    application_instructions_te: 'సమీప CSC కేంద్రంలో లేదా అధికారిక పోర్టల్‌లో నమోదు చేసుకోండి.',
    official_url: 'https://pmkisan.gov.in/',
    last_verified_date: '2026-10-15',
    is_demo_data: true,
    is_active: true,
    eligibility_rules: [{ id: 1, allowed_state: null, min_land_acres: '0.10', max_land_acres: null, rule_description_en: 'Cultivable landholding farmer families across India.', rule_description_te: 'సాగు భూమి కలిగిన రైతు కుటుంబాలు.' }],
  },
  {
    id: 2,
    scheme_code: 'DEMO-TS-INVESTMENT',
    title_en: 'State Crop Investment Support (Telangana Demo Reference)',
    title_te: 'రాష్ట్ర పంట పెట్టుబడి సహాయం (తెలంగాణ డెమో)',
    scope: 'state',
    state: 'Telangana',
    department_en: 'Department of Agriculture, Telangana',
    summary_en: 'Sample state-level seasonal input assistance record for Telangana landholding farmers.',
    summary_te: 'తెలంగాణ రైతులకు సీజనల్ పెట్టుబడి సహాయ నమూనా సమాచారం.',
    benefit_amount_desc: 'Seasonal Per-Acre Input Support (Demo Reference)',
    required_documents_en: 'Telangana Pattadar Passbook, Aadhaar Card, Bank Account.',
    required_documents_te: 'తెలంగాణ పట్టాదార్ పాస్‌బుక్, ఆధార్, బ్యాంకు ఖాతా.',
    application_instructions_en: 'Verify land records with Mandal Agricultural Officer.',
    application_instructions_te: 'మండల వ్యవసాయ అధికారి వద్ద భూమి వివరాలు ధృవీకరించుకోండి.',
    official_url: 'https://agri.telangana.gov.in/',
    last_verified_date: '2026-10-15',
    is_demo_data: true,
    is_active: true,
    eligibility_rules: [{ id: 2, allowed_state: 'Telangana', min_land_acres: '0.25', max_land_acres: '10.00', rule_description_en: 'Telangana farmers up to 10 acres.', rule_description_te: 'తెలంగాణలో 10 ఎకరాల లోపు రైతులు.' }],
  },
];

export const PREVIEW_ARTICLES = [
  {
    id: 1,
    slug: 'paddy-awd-water-saving',
    category_id: 3,
    category_name_en: 'Soil Health & Irrigation',
    category_name_te: 'నేల ఆరోగ్యం మరియు నీటి యాజమాన్యం',
    crop_id: 1,
    author_id: 102,
    author_name: 'Dr. Srinivas Rao',
    status: 'published',
    published_at: todayIso,
    translations: [
      {
        id: 1,
        language: 'en',
        title: 'Alternate Wetting and Drying (AWD) in Paddy',
        summary: 'Save up to 25% irrigation water while strengthening paddy root systems.',
        content: 'Alternate Wetting and Drying (AWD) uses a simple perforated field water tube to monitor water depth below the soil surface. Allow water to subside to 15 cm below surface before re-irrigating to 5 cm, except during active flowering.',
      },
      {
        id: 2,
        language: 'te',
        title: 'వరిలో తడి-ఆరు (AWD) నీటి యాజమాన్య పద్ధతి',
        summary: '25% వరకు సాగునీటిని ఆదా చేస్తూ బలమైన వేర్లను పెంచే విధానం.',
        content: 'వరి పొలంలో ఫీల్డ్ వాటర్ ట్యూబ్‌ను అమర్చి నీటి మట్టాన్ని గమనించాలి. పూత దశలో తప్ప మిగిలిన దశల్లో 15 సెం.మీ లోతుకు నీరు తగ్గిన తర్వాతే మళ్ళీ నీరు పెట్టాలి.',
      },
    ],
  },
];

export const PREVIEW_QUESTIONS = [
  {
    id: 1,
    farmer_id: 101,
    farmer_name: 'Ramesh Reddy',
    crop_id: 1,
    category: 'pest_control',
    title: 'Yellowing leaf tips observed in 35-day Samba Masuri paddy',
    description: 'Noticing slight yellowing on older leaf tips after recent rains in Warangal plot.',
    status: 'answered',
    created_at: addDaysIso(-2),
    updated_at: addDaysIso(-1),
    answers: [
      {
        id: 1,
        question_id: 1,
        expert_id: 102,
        expert_name: 'Dr. Srinivas Rao',
        answer_text: 'Drain standing water for 2 days to aerate roots and apply 25 kg Urea + 10 kg Zinc Sulphate if deficiency persists.',
        is_accepted: false,
        created_at: addDaysIso(-1),
      },
    ],
    comments: [],
  },
];

export const PREVIEW_NOTIFICATIONS = [
  {
    id: 1,
    type: 'crop_task',
    title_en: 'Today: First Urea top dressing & weed control',
    title_te: 'నేడు: మొదటి యూరియా మరియు కలుపు నివారణ',
    message_en: 'East Canal Plot (Paddy) has 1 pending fertilizer task scheduled today.',
    message_te: 'తూర్పు కాలువ పొలం (వరి) లో నేడు ఎరువు వేసే పని ఉంది.',
    action_url: '/crops',
    is_read: false,
    created_at: todayIso,
  },
];
