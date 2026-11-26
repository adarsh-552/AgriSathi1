from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.enums import ArticleStatus, CropSeason, RiskSeverity, SchemeScope, TaskCategory, UserRole
from app.core.config import get_settings
from app.core.security import hash_password
from app.modules.auth.models import User
from app.modules.crops.models import Crop, CropRiskWindow, CropStage, CropTask, CropTemplate
from app.modules.knowledge.models import ArticleCategory, ArticleTranslation, KnowledgeArticle
from app.modules.markets.models import Commodity, DataSyncLog, Market, MarketPrice
from app.modules.schemes.models import GovernmentScheme, SchemeEligibilityRule
from app.modules.users.models import ExpertProfile, FarmerProfile


def seed_reference_data(db: Session) -> None:
    """Populate idempotent domain reference data and clearly-marked demo datasets."""
    settings = get_settings()
    now = datetime.now(timezone.utc)

    # 1. Optional environment-configured initial Admin (never hardcoded password)
    if settings.INITIAL_ADMIN_PASSWORD:
        existing_admin = db.scalar(
            select(User).where(User.email == settings.INITIAL_ADMIN_EMAIL)
        )
        if not existing_admin:
            db.add(
                User(
                    email=settings.INITIAL_ADMIN_EMAIL,
                    full_name="AgriSathi Platform Admin",
                    password_hash=hash_password(settings.INITIAL_ADMIN_PASSWORD),
                    role=UserRole.ADMIN.value,
                    preferred_language="en",
                    is_active=True,
                    is_verified=True,
                )
            )
            db.flush()

    # 2. Crops & Lifecycle Templates
    if not db.scalar(select(Crop.id).limit(1)):
        paddy = Crop(
            slug="paddy-samba-masuri",
            name_en="Paddy (Rice)",
            name_te="వరి (సాంబ మసూరి)",
            scientific_name="Oryza sativa",
            category="Cereals",
            default_season=CropSeason.KHARIF.value,
            description_en="High-yielding Kharif and Rabi staple grain suited for irrigated alluvial and clay-loam basins.",
            description_te="ఖరీఫ్ మరియు రబీ సీజన్లలో సాగు చేసే ప్రధాన ఆహార పంట.",
        )
        cotton = Crop(
            slug="cotton-bt",
            name_en="Cotton",
            name_te="పత్తి",
            scientific_name="Gossypium hirsutum",
            category="Commercial Crops",
            default_season=CropSeason.KHARIF.value,
            description_en="Rainfed and irrigated black-soil fiber crop across Telangana and Andhra Pradesh.",
            description_te="నల్లరేగడి నేలల్లో సాగు చేసే ప్రధాన వాణిజ్య పంట.",
        )
        chilli = Crop(
            slug="chilli-guntur",
            name_en="Chilli",
            name_te="మిరప",
            scientific_name="Capsicum annuum",
            category="Spices & Horticulture",
            default_season=CropSeason.RABI.value,
            description_en="High-value commercial spice crop grown extensively in Guntur, Khammam, and Warangal.",
            description_te="గుంటూరు, ఖమ్మం, వరంగల్ ప్రాంతాల్లో సాగు చేసే ప్రధాన వాణిజ్య పంట.",
        )
        maize = Crop(
            slug="maize-hybrid",
            name_en="Maize",
            name_te="మొక్కజొన్న",
            scientific_name="Zea mays",
            category="Cereals",
            default_season=CropSeason.RABI.value,
            description_en="Versatile cereal crop with strong poultry feed and starch market demand.",
            description_te="రబీ మరియు ఖరీఫ్‌లో సాగు చేసే బహుళ ప్రయోజన పంట.",
        )
        db.add_all([paddy, cotton, chilli, maize])
        db.flush()

        paddy_tpl = CropTemplate(
            crop_id=paddy.id,
            name_en="BPT-5204 Samba Masuri (135 Days)",
            name_te="BPT-5204 సాంబ మసూరి (135 రోజులు)",
            variety="BPT-5204",
            region="Telangana & Coastal AP",
            season=CropSeason.KHARIF.value,
            duration_days=135,
            water_requirement="High (Standing 2-5cm)",
            soil_preference="Clay Loam / Alluvial",
            is_default=True,
        )
        cotton_tpl = CropTemplate(
            crop_id=cotton.id,
            name_en="BG-II Hybrid Cotton (160 Days)",
            name_te="BG-II హైబ్రిడ్ పత్తి (160 రోజులు)",
            variety="BG-II",
            region="Deccan Black Soil",
            season=CropSeason.KHARIF.value,
            duration_days=160,
            water_requirement="Moderate (Drip/Furrow)",
            soil_preference="Deep Black Cotton Soil",
            is_default=True,
        )
        chilli_tpl = CropTemplate(
            crop_id=chilli.id,
            name_en="Teja / Sannam Chilli (150 Days)",
            name_te="తేజ మిరప (150 రోజులు)",
            variety="Teja S17",
            region="Guntur & Khammam",
            season=CropSeason.RABI.value,
            duration_days=150,
            water_requirement="Moderate (Drip Recommended)",
            soil_preference="Well-drained Black / Red Loam",
            is_default=True,
        )
        maize_tpl = CropTemplate(
            crop_id=maize.id,
            name_en="Single-Cross Hybrid Maize (110 Days)",
            name_te="హైబ్రిడ్ మొక్కజొన్న (110 రోజులు)",
            variety="DHM-117",
            region="Telangana Plains",
            season=CropSeason.RABI.value,
            duration_days=110,
            water_requirement="Moderate",
            soil_preference="Red Loam / Sandy Loam",
            is_default=True,
        )
        db.add_all([paddy_tpl, cotton_tpl, chilli_tpl, maize_tpl])
        db.flush()

        # Paddy Stages & Tasks
        p_s1 = CropStage(
            template_id=paddy_tpl.id,
            stage_order=1,
            name_en="Nursery & Transplanting",
            name_te="నారుమడి మరియు నాట్లు",
            start_day=0,
            end_day=25,
            description_en="Seed treatment, nursery bed management, and main field puddling.",
            description_te="విత్తన శుద్ధి, నారుమడి సంరక్షణ మరియు ప్రధాన పొలంలో నాట్లు.",
        )
        p_s2 = CropStage(
            template_id=paddy_tpl.id,
            stage_order=2,
            name_en="Active Tillering",
            name_te="పిలకలు పెట్టే దశ",
            start_day=26,
            end_day=55,
            description_en="Top dressing nitrogen, weed management, and shallow water maintenance.",
            description_te="నత్రజని ఎరువు, కలుపు నివారణ మరియు నీటి యాజమాన్యం.",
        )
        p_s3 = CropStage(
            template_id=paddy_tpl.id,
            stage_order=3,
            name_en="Panicle Initiation & Flowering",
            name_te="పొట్ట మరియు పూత దశ",
            start_day=56,
            end_day=95,
            description_en="Potash application and pest vigilance for BPH and stem borer.",
            description_te="పొటాష్ వేయడం మరియు దోమపోటు/కాండం తొలుచు పురుగు నివారణ.",
        )
        p_s4 = CropStage(
            template_id=paddy_tpl.id,
            stage_order=4,
            name_en="Grain Filling & Harvest",
            name_te="గింజ పాలు పోసుకోవడం మరియు కోత",
            start_day=96,
            end_day=135,
            description_en="Drain field 10 days before harvest and dry grain to 14% moisture.",
            description_te="కోతకు 10 రోజుల ముందు నీరు తీసివేయాలి మరియు ధాన్యాన్ని ఆరబెట్టాలి.",
        )
        db.add_all([p_s1, p_s2, p_s3, p_s4])
        db.flush()

        db.add_all([
            CropTask(
                stage_id=p_s1.id,
                title_en="Carbendazim seed treatment & nursery sowing",
                title_te="విత్తన శుద్ధి మరియు నారుమడి విత్తడం",
                instructions_en="Treat 25 kg seed/acre with Carbendazim 2g/kg seed before soaking.",
                instructions_te="ఎకరాకు 25 కిలోల విత్తనాలను కార్బెండజిమ్ తో శుద్ధి చేయాలి.",
                category=TaskCategory.SOWING.value,
                offset_days=1,
                is_critical=True,
            ),
            CropTask(
                stage_id=p_s1.id,
                title_en="Basal DAP & Zinc Sulphate application before transplanting",
                title_te="నాట్లకు ముందు బేసల్ డి.ఎ.పి మరియు జింక్ వేయడం",
                instructions_en="Apply 50 kg DAP and 20 kg Zinc Sulphate per acre during final puddling.",
                instructions_te="చివరి దమ్ములో ఎకరాకు 50 కిలోల డి.ఎ.పి మరియు 20 కిలోల జింక్ సల్ఫేట్ వేయాలి.",
                category=TaskCategory.FERTILIZER.value,
                offset_days=21,
                is_critical=True,
            ),
            CropTask(
                stage_id=p_s2.id,
                title_en="First Urea top dressing & weed control",
                title_te="మొదటి యూరియా మరియు కలుపు నివారణ",
                instructions_en="Apply 35 kg Urea/acre and maintain 2-3 cm water level.",
                instructions_te="ఎకరాకు 35 కిలోల యూరియా వేసి 2-3 సెం.మీ నీరు నిల్వ ఉంచాలి.",
                category=TaskCategory.FERTILIZER.value,
                offset_days=35,
                is_critical=True,
            ),
            CropTask(
                stage_id=p_s2.id,
                title_en="Alternate wetting & drying irrigation cycle",
                title_te="నీటి తడి మరియు ఆరబెట్టే విధానం",
                instructions_en="Irrigate when hairline cracks appear to encourage strong root tillers.",
                instructions_te="వేర్లు బలంగా పెరగడానికి పొలంలో నీటిని నియంత్రించాలి.",
                category=TaskCategory.IRRIGATION.value,
                offset_days=45,
                is_critical=False,
            ),
            CropTask(
                stage_id=p_s3.id,
                title_en="Panicle stage Potash + Urea booster",
                title_te="పొట్ట దశలో పొటాష్ మరియు యూరియా",
                instructions_en="Apply 25 kg MOP and 25 kg Urea/acre at panicle initiation.",
                instructions_te="పొట్ట దశలో ఎకరాకు 25 కిలోల పొటాష్ మరియు 25 కిలోల యూరియా వేయాలి.",
                category=TaskCategory.FERTILIZER.value,
                offset_days=65,
                is_critical=True,
            ),
            CropTask(
                stage_id=p_s3.id,
                title_en="Scout alleys for Brown Planthopper (BPH)",
                title_te="దోమపోటు (BPH) కోసం పంట పరిశీలన",
                instructions_en="Part crop hills at base; spray recommended botanical/insecticide only above ETL.",
                instructions_te="పంట అడుగు భాగాన్ని పరిశీలించి దోమపోటు ఉంటే నివారణ చర్యలు తీసుకోవాలి.",
                category=TaskCategory.PEST_CONTROL.value,
                offset_days=75,
                is_critical=True,
            ),
            CropTask(
                stage_id=p_s4.id,
                title_en="Drain standing water prior to harvest",
                title_te="కోతకు ముందు పొలంలో నీరు తీసివేయడం",
                instructions_en="Stop irrigation 10-12 days before expected harvest for uniform ripening.",
                instructions_te="కోతకు 10-12 రోజుల ముందు నీరు ఆపివేయాలి.",
                category=TaskCategory.IRRIGATION.value,
                offset_days=120,
                is_critical=True,
            ),
            CropTask(
                stage_id=p_s4.id,
                title_en="Harvesting & moisture testing (14%)",
                title_te="వరి కోత మరియు తేమ పరీక్ష (14%)",
                instructions_en="Harvest when 80% grains turn golden straw color.",
                instructions_te="80 శాతం గింజలు బంగారు రంగులోకి మారినప్పుడు కోత కోయాలి.",
                category=TaskCategory.HARVEST.value,
                offset_days=134,
                is_critical=True,
            ),
        ])

        db.add_all([
            CropRiskWindow(
                template_id=paddy_tpl.id,
                pest_or_disease_en="Yellow Stem Borer",
                pest_or_disease_te="కాండం తొలుచు పురుగు",
                start_day=25,
                end_day=65,
                severity=RiskSeverity.HIGH.value,
                symptoms_en="Dead hearts in vegetative stage; white ears during panicle emergence.",
                symptoms_te="పిలక దశలో మొవ్వు ఎండిపోవడం మరియు కంకి దశలో తెల్లకంకి.",
                mitigation_en="Install 4 pheromone traps/acre and avoid excessive nitrogen.",
                mitigation_te="ఎకరాకు 4 లింగాకర్షక బుట్టలు అమర్చండి మరియు అధిక నత్రజనిని నివారించండి.",
            ),
            CropRiskWindow(
                template_id=paddy_tpl.id,
                pest_or_disease_en="Brown Planthopper (BPH) & Neck Blast",
                pest_or_disease_te="దోమపోటు మరియు మెడ విరుపు తెగులు",
                start_day=65,
                end_day=110,
                severity=RiskSeverity.HIGH.value,
                symptoms_en="Circular hopperburn patches and blackened panicle necks.",
                symptoms_te="పొలంలో వలయాకారంలో పంట ఎండిపోవడం మరియు కంకి మెడ నల్లబడటం.",
                mitigation_en="Maintain alleyways every 2m, drain excess water, apply targeted spray.",
                mitigation_te="ప్రతి 2 మీటర్లకు కాలిబాటలు ఉంచి, అదనపు నీటిని బయటకు పంపాలి.",
            ),
        ])

        # Cotton Stages & Tasks
        c_s1 = CropStage(
            template_id=cotton_tpl.id,
            stage_order=1,
            name_en="Sowing & Emergence",
            name_te="విత్తడం మరియు మొలక దశ",
            start_day=0,
            end_day=25,
            description_en="Ridge and furrow sowing with intercrop border.",
            description_te="బోదె మరియు కాలువల పద్ధతిలో విత్తడం.",
        )
        c_s2 = CropStage(
            template_id=cotton_tpl.id,
            stage_order=2,
            name_en="Square & Flowering",
            name_te="గూడ మరియు పూత దశ",
            start_day=26,
            end_day=85,
            description_en="Sucking pest monitoring and balanced nutrition.",
            description_te="రసం పీల్చే పురుగుల నివారణ మరియు పోషక యాజమాన్యం.",
        )
        c_s3 = CropStage(
            template_id=cotton_tpl.id,
            stage_order=3,
            name_en="Boll Development & Picking",
            name_te="కాయ అభివృద్ధి మరియు తీత",
            start_day=86,
            end_day=160,
            description_en="Pink bollworm monitoring and clean dry picking.",
            description_te="గులాబీ రంగు పురుగు నివారణ మరియు శుభ్రమైన పత్తి తీత.",
        )
        db.add_all([c_s1, c_s2, c_s3])
        db.flush()
        db.add_all([
            CropTask(
                stage_id=c_s1.id,
                title_en="Precision dibbling at 90x60 cm spacing",
                title_te="90x60 సెం.మీ దూరంలో విత్తనాలు నాటడం",
                instructions_en="Sow 2 packets/acre after sufficient pre-monsoon soil moisture.",
                instructions_te="సరైన తేమ ఉన్నప్పుడు ఎకరాకు 2 ప్యాకెట్లు నాటాలి.",
                category=TaskCategory.SOWING.value,
                offset_days=1,
                is_critical=True,
            ),
            CropTask(
                stage_id=c_s2.id,
                title_en="Install yellow sticky traps for whitefly/jassids",
                title_te="తెల్లదోమ కోసం పసుపు రంగు అట్టలు పెట్టడం",
                instructions_en="Place 8-10 yellow sticky traps/acre at canopy height.",
                instructions_te="ఎకరాకు 8-10 పసుపు అట్టలు పంట ఎత్తులో అమర్చాలి.",
                category=TaskCategory.PEST_CONTROL.value,
                offset_days=40,
                is_critical=True,
            ),
            CropTask(
                stage_id=c_s3.id,
                title_en="First clean cotton picking",
                title_te="మొదటి పత్తి తీత",
                instructions_en="Pick fully burst dry bolls in morning hours free of leaf trash.",
                instructions_te="బాగా పగిలిన కాయల నుండి శుభ్రమైన పత్తిని సేకరించాలి.",
                category=TaskCategory.HARVEST.value,
                offset_days=130,
                is_critical=True,
            ),
        ])
        db.add(
            CropRiskWindow(
                template_id=cotton_tpl.id,
                pest_or_disease_en="Pink Bollworm",
                pest_or_disease_te="గులాబీ రంగు కాయ తొలుచు పురుగు",
                start_day=60,
                end_day=140,
                severity=RiskSeverity.HIGH.value,
                symptoms_en="Rosette flowers and stained lint inside green bolls.",
                symptoms_te="గులాబీ పూల వంటి ఆకారం మరియు కాయ లోపల పత్తి దెబ్బతినడం.",
                mitigation_en="Use pheromone traps, destroy rosette flowers, follow timely crop termination.",
                mitigation_te="లింగాకర్షక బుట్టలు వాడి, దెబ్బతిన్న పూలను నాశనం చేయాలి.",
            )
        )

        # Chilli & Maize starter stages so every template is actionable
        ch_s1 = CropStage(
            template_id=chilli_tpl.id,
            stage_order=1,
            name_en="Transplanting & Establishment",
            name_te="నాట్లు మరియు ప్రారంభ దశ",
            start_day=0,
            end_day=35,
            description_en="Raised bed transplanting with drip irrigation.",
            description_te="ఎత్తైన మడులపై డ్రిప్ నీటితో నాట్లు.",
        )
        ch_s2 = CropStage(
            template_id=chilli_tpl.id,
            stage_order=2,
            name_en="Flowering & Pod Picking",
            name_te="పూత మరియు కాయల దశ",
            start_day=36,
            end_day=150,
            description_en="Thrips/mites management and staggered red chilli picking.",
            description_te="తామర పురుగు నివారణ మరియు ఎర్ర మిరప కోత.",
        )
        db.add_all([ch_s1, ch_s2])
        db.flush()
        db.add_all([
            CropTask(
                stage_id=ch_s1.id,
                title_en="Transplant 35-day seedlings on raised beds",
                title_te="35 రోజుల నారును మడులపై నాటడం",
                instructions_en="Maintain 75x45 cm spacing and irrigate immediately via drip.",
                instructions_te="75x45 సెం.మీ దూరంలో నాటి వెంటనే డ్రిప్ ద్వారా నీరు ఇవ్వాలి.",
                category=TaskCategory.SOWING.value,
                offset_days=1,
                is_critical=True,
            ),
            CropTask(
                stage_id=ch_s2.id,
                title_en="Blue sticky traps for Chilli Thrips",
                title_te="తామర పురుగు కోసం నీలం అట్టలు",
                instructions_en="Monitor upward leaf curl symptoms weekly.",
                instructions_te="ఆకులు పైకి ముడుచుకోవడం గమనించి నీలం అట్టలు అమర్చాలి.",
                category=TaskCategory.PEST_CONTROL.value,
                offset_days=50,
                is_critical=True,
            ),
        ])

        m_s1 = CropStage(
            template_id=maize_tpl.id,
            stage_order=1,
            name_en="Sowing & Vegetative Growth",
            name_te="విత్తడం మరియు పెరుగుదల దశ",
            start_day=0,
            end_day=45,
            description_en="Ridge sowing and fall armyworm vigilance.",
            description_te="కత్తెర పురుగు నివారణ మరియు ఎరువుల యాజమాన్యం.",
        )
        m_s2 = CropStage(
            template_id=maize_tpl.id,
            stage_order=2,
            name_en="Tasseling, Cob Filling & Harvest",
            name_te="కంకి మరియు కోత దశ",
            start_day=46,
            end_day=110,
            description_en="Critical moisture at silking and cob harvesting.",
            description_te="పూత దశలో నీటి తడి మరియు కంకుల కోత.",
        )
        db.add_all([m_s1, m_s2])
        db.flush()
        db.add_all([
            CropTask(
                stage_id=m_s1.id,
                title_en="Whorl scouting for Fall Armyworm",
                title_te="కత్తెర పురుగు కోసం సుడి పరిశీలన",
                instructions_en="Check central leaf whorl at 15-20 days after sowing.",
                instructions_te="విత్తిన 15-20 రోజులకు మొక్క సుడిని పరిశీలించాలి.",
                category=TaskCategory.PEST_CONTROL.value,
                offset_days=18,
                is_critical=True,
            ),
            CropTask(
                stage_id=m_s2.id,
                title_en="Critical irrigation at tasseling & silking",
                title_te="కంకి మరియు పూత దశలో నీటి తడి",
                instructions_en="Avoid moisture stress during pollination for full grain set.",
                instructions_te="గింజలు బాగా పట్టడానికి పూత దశలో నీటి లోపం రాకుండా చూడాలి.",
                category=TaskCategory.IRRIGATION.value,
                offset_days=55,
                is_critical=True,
            ),
        ])

    # 3. Demo Mandi Markets, Commodities, and 14-day Historical Prices (explicitly marked is_demo_data=True)
    if not db.scalar(select(Market.id).limit(1)):
        markets = [
            Market(
                market_code="TS-WGL-01",
                name_en="Warangal (Enumamula) Mandi",
                name_te="వరంగల్ (ఎనుమాముల) మార్కెట్",
                state="Telangana",
                district="Warangal",
            ),
            Market(
                market_code="TS-KHM-01",
                name_en="Khammam Agricultural Market",
                name_te="ఖమ్మం వ్యవసాయ మార్కెట్",
                state="Telangana",
                district="Khammam",
            ),
            Market(
                market_code="AP-GNT-01",
                name_en="Guntur Mirchi Yard",
                name_te="గుంటూరు మిర్చి యార్డ్",
                state="Andhra Pradesh",
                district="Guntur",
            ),
            Market(
                market_code="TS-NZB-01",
                name_en="Nizamabad Market Yard",
                name_te="నిజామాబాద్ మార్కెట్ యార్డ్",
                state="Telangana",
                district="Nizamabad",
            ),
        ]
        commodities = [
            Commodity(
                commodity_code="PADDY-BPT",
                name_en="Paddy (Samba Masuri)",
                name_te="వరి (సాంబ మసూరి)",
                variety="Grade A",
                unit="Quintal",
            ),
            Commodity(
                commodity_code="COTTON-LONG",
                name_en="Cotton (Long Staple)",
                name_te="పత్తి (లాంగ్ స్టేపుల్)",
                variety="MCU-5 / BG-II",
                unit="Quintal",
            ),
            Commodity(
                commodity_code="CHILLI-TEJA",
                name_en="Dry Chilli (Teja)",
                name_te="ఎండు మిరప (తేజ)",
                variety="Teja S17",
                unit="Quintal",
            ),
            Commodity(
                commodity_code="MAIZE-YEL",
                name_en="Maize (Yellow)",
                name_te="మొక్కజొన్న (పసుపు)",
                variety="Hybrid",
                unit="Quintal",
            ),
        ]
        db.add_all(markets + commodities)
        db.flush()

        base_prices = {
            "PADDY-BPT": (Decimal("2260.00"), Decimal("2480.00"), Decimal("2380.00")),
            "COTTON-LONG": (Decimal("6950.00"), Decimal("7480.00"), Decimal("7220.00")),
            "CHILLI-TEJA": (Decimal("17200.00"), Decimal("20400.00"), Decimal("18900.00")),
            "MAIZE-YEL": (Decimal("2090.00"), Decimal("2310.00"), Decimal("2215.00")),
        }

        today = date.today()
        price_rows: list[MarketPrice] = []
        for m_idx, market in enumerate(markets):
            for c_idx, comm in enumerate(commodities):
                p_min, p_max, p_mod = base_prices[comm.commodity_code]
                market_offset = Decimal((m_idx - 1) * 45)
                for day_offset in range(13, -1, -1):
                    wave = Decimal(((13 - day_offset + c_idx) % 5 - 2) * 35)
                    arrival = today - timedelta(days=day_offset)
                    price_rows.append(
                        MarketPrice(
                            market_id=market.id,
                            commodity_id=comm.id,
                            arrival_date=arrival,
                            min_price=p_min + market_offset + wave,
                            max_price=p_max + market_offset + wave,
                            modal_price=p_mod + market_offset + wave,
                            source_name="AgriSathi Demo Dataset (Agmarknet API Key Not Configured)",
                            is_demo_data=True,
                        )
                    )
        db.add_all(price_rows)
        db.add(
            DataSyncLog(
                provider="AgriSathi Demo Seed",
                status="completed",
                records_synced=len(price_rows),
                is_demo_fallback=True,
                message="Loaded sample mandi dataset clearly marked as demo data.",
                started_at=now,
                completed_at=now,
            )
        )

    # 4. Demo Government Schemes (clearly marked is_demo_data=True)
    if not db.scalar(select(GovernmentScheme.id).limit(1)):
        s_pmkisan = GovernmentScheme(
            scheme_code="DEMO-PM-KISAN",
            title_en="PM-KISAN Income Support (Demo Reference)",
            title_te="పీఎం-కిసాన్ ఆదాయ సహాయ పథకం (డెమో సమాచారం)",
            scope=SchemeScope.CENTRAL.value,
            state=None,
            department_en="Ministry of Agriculture & Farmers Welfare",
            summary_en="Sample reference record illustrating direct income support installments for eligible landholding farmer families. Verify current criteria on the official portal.",
            summary_te="అర్హులైన రైతు కుటుంబాలకు ఆర్థిక సహాయాన్ని వివరించే నమూనా సమాచారం. దయచేసి అధికారిక పోర్టల్‌లో తనిఖీ చేయండి.",
            benefit_amount_desc="Rs. 6,000 / year (Illustrative Demo Reference)",
            required_documents_en="Aadhaar Card, Land Record (Pattadar Passbook), Bank Passbook linked to Aadhaar.",
            required_documents_te="ఆధార్ కార్డు, పట్టాదార్ పాస్‌బుక్, బ్యాంకు ఖాతా వివరాలు.",
            application_instructions_en="Visit the official PM-KISAN portal or nearest CSC/Mandal agriculture office for e-KYC and registration.",
            application_instructions_te="అధికారిక పీఎం-కిసాన్ పోర్టల్ లేదా మీ సమీప రైతు వేదిక / CSC కేంద్రంలో నమోదు చేసుకోండి.",
            official_url="https://pmkisan.gov.in/",
            last_verified_date=date(2026, 10, 15),
            is_demo_data=True,
        )
        s_pmfby = GovernmentScheme(
            scheme_code="DEMO-PMFBY",
            title_en="Pradhan Mantri Fasal Bima Yojana (Demo Reference)",
            title_te="ప్రధానమంత్రి ఫసల్ బీమా యోజన (డెమో సమాచారం)",
            scope=SchemeScope.CENTRAL.value,
            state=None,
            department_en="Department of Agriculture & Cooperation",
            summary_en="Sample reference record for crop insurance protection against natural calamities, pests, and post-harvest losses.",
            summary_te="ప్రకృతి వైపరీత్యాలు మరియు చీడపీడల నుండి పంట రక్షణకు ఉద్దేశించిన బీమా నమూనా సమాచారం.",
            benefit_amount_desc="Subsidized Crop Loss Coverage (Demo Reference)",
            required_documents_en="Sowing Certificate, Land Ownership / Tenancy Document, Bank Account, Aadhaar.",
            required_documents_te="పంట వేసిన ధృవీకరణ పత్రం, భూమి పత్రాలు, ఆధార్ మరియు బ్యాంకు ఖాతా.",
            application_instructions_en="Enroll before seasonal cut-off dates via bank branch, CSC, or official PMFBY portal.",
            application_instructions_te="సీజన్ గడువుకు ముందే బ్యాంకు లేదా అధికారిక పోర్టల్ ద్వారా నమోదు చేసుకోండి.",
            official_url="https://pmfby.gov.in/",
            last_verified_date=date(2026, 10, 15),
            is_demo_data=True,
        )
        s_ts_rythu = GovernmentScheme(
            scheme_code="DEMO-TS-INVESTMENT",
            title_en="State Crop Investment Support (Telangana Demo Reference)",
            title_te="రాష్ట్ర పంట పెట్టుబడి సహాయం (తెలంగాణ డెమో సమాచారం)",
            scope=SchemeScope.STATE.value,
            state="Telangana",
            department_en="Department of Agriculture, Telangana",
            summary_en="Sample state-level seasonal input assistance record for Telangana landholding farmers.",
            summary_te="తెలంగాణ రైతులకు సీజనల్ పెట్టుబడి సహాయాన్ని వివరించే నమూనా సమాచారం.",
            benefit_amount_desc="Seasonal Per-Acre Input Support (Demo Reference)",
            required_documents_en="Telangana Pattadar Passbook, Aadhaar Card, Active Bank Account.",
            required_documents_te="తెలంగాణ పట్టాదార్ పాస్‌బుక్, ఆధార్ కార్డు, బ్యాంకు ఖాతా.",
            application_instructions_en="Verify land records with local Mandal Agricultural Officer (MAO) and check portal announcements.",
            application_instructions_te="మండల వ్యవసాయ అధికారి (MAO) వద్ద భూమి వివరాలను ధృవీకరించుకోండి.",
            official_url="https://agri.telangana.gov.in/",
            last_verified_date=date(2026, 10, 15),
            is_demo_data=True,
        )
        s_ap_annadata = GovernmentScheme(
            scheme_code="DEMO-AP-INPUT",
            title_en="State Micro-Irrigation & Input Subsidy (AP Demo Reference)",
            title_te="రాష్ట్ర సూక్ష్మ నీటిపారుదల రాయితీ (ఆంధ్రప్రదేశ్ డెమో)",
            scope=SchemeScope.STATE.value,
            state="Andhra Pradesh",
            department_en="Department of Agriculture, Andhra Pradesh",
            summary_en="Sample state-level drip/sprinkler irrigation and input subsidy reference for AP farmers.",
            summary_te="ఆంధ్రప్రదేశ్ రైతులకు డ్రిప్ మరియు స్ప్రింక్లర్ రాయితీని వివరించే నమూనా సమాచారం.",
            benefit_amount_desc="Up to 55%-90% Drip Subsidy (Demo Reference)",
            required_documents_en="Webland Adangal / 1B, Aadhaar Card, Soil & Water Test Summary.",
            required_documents_te="అడంగల్ / 1B, ఆధార్ కార్డు, భూమి మరియు నీటి పరీక్ష నివేదిక.",
            application_instructions_en="Apply through local Rythu Bharosa Kendra (RBK) / Village Agriculture Assistant.",
            application_instructions_te="సమీప రైతు భరోసా కేంద్రం (RBK) ద్వారా దరఖాస్తు చేసుకోండి.",
            official_url="https://www.apagrisnet.gov.in/",
            last_verified_date=date(2026, 10, 15),
            is_demo_data=True,
        )
        db.add_all([s_pmkisan, s_pmfby, s_ts_rythu, s_ap_annadata])
        db.flush()

        db.add_all([
            SchemeEligibilityRule(
                scheme_id=s_pmkisan.id,
                allowed_state=None,
                min_land_acres=Decimal("0.10"),
                max_land_acres=None,
                farmer_category=None,
                rule_description_en="Cultivable landholding farmer families across India.",
                rule_description_te="దేశవ్యాప్తంగా సాగు భూమి కలిగిన రైతు కుటుంబాలు.",
            ),
            SchemeEligibilityRule(
                scheme_id=s_pmfby.id,
                allowed_state=None,
                min_land_acres=Decimal("0.10"),
                max_land_acres=None,
                farmer_category=None,
                rule_description_en="All farmers growing notified crops in insured areas.",
                rule_description_te="నోటిఫైడ్ పంటలు సాగు చేసే రైతులందరూ.",
            ),
            SchemeEligibilityRule(
                scheme_id=s_ts_rythu.id,
                allowed_state="Telangana",
                min_land_acres=Decimal("0.25"),
                max_land_acres=Decimal("10.00"),
                farmer_category="small",
                rule_description_en="Telangana farmers holding up to 10 acres of agricultural land.",
                rule_description_te="తెలంగాణలో 10 ఎకరాల లోపు సాగు భూమి కలిగిన రైతులు.",
            ),
            SchemeEligibilityRule(
                scheme_id=s_ap_annadata.id,
                allowed_state="Andhra Pradesh",
                min_land_acres=Decimal("0.50"),
                max_land_acres=Decimal("12.50"),
                farmer_category=None,
                rule_description_en="Andhra Pradesh small & marginal farmers adopting drip irrigation.",
                rule_description_te="ఆంధ్రప్రదేశ్‌లో డ్రిప్ సాగు చేపట్టే చిన్న, సన్నకారు రైతులు.",
            ),
        ])

    # 5. Bilingual Knowledge Base Categories & Articles (needs a system/author user if none exists)
    if not db.scalar(select(ArticleCategory.id).limit(1)):
        cat_guides = ArticleCategory(
            slug="crop-guides",
            name_en="Crop Cultivation Guides",
            name_te="పంట సాగు మార్గదర్శకాలు",
        )
        cat_pests = ArticleCategory(
            slug="pest-disease",
            name_en="Pest & Disease Management",
            name_te="చీడపీడలు మరియు తెగుళ్ల నివారణ",
        )
        cat_water = ArticleCategory(
            slug="soil-irrigation",
            name_en="Soil Health & Irrigation",
            name_te="నేల ఆరోగ్యం మరియు నీటి యాజమాన్యం",
        )
        db.add_all([cat_guides, cat_pests, cat_water])
        db.flush()

        # Ensure a non-privileged system editorial author exists if no user exists yet
        author = db.scalar(select(User).limit(1))
        if author:
            paddy = db.scalar(select(Crop).where(Crop.slug == "paddy-samba-masuri"))
            cotton = db.scalar(select(Crop).where(Crop.slug == "cotton-bt"))

            a1 = KnowledgeArticle(
                slug="paddy-awd-water-saving",
                category_id=cat_water.id,
                crop_id=paddy.id if paddy else None,
                author_id=author.id,
                reviewer_id=author.id,
                status=ArticleStatus.PUBLISHED.value,
                published_at=now,
            )
            a2 = KnowledgeArticle(
                slug="cotton-pink-bollworm-ipm",
                category_id=cat_pests.id,
                crop_id=cotton.id if cotton else None,
                author_id=author.id,
                reviewer_id=author.id,
                status=ArticleStatus.PUBLISHED.value,
                published_at=now,
            )
            db.add_all([a1, a2])
            db.flush()
            db.add_all([
                ArticleTranslation(
                    article_id=a1.id,
                    language="en",
                    title="Alternate Wetting and Drying (AWD) in Paddy",
                    summary="Save up to 25% irrigation water while strengthening paddy root systems and reducing methane emissions.",
                    content="Alternate Wetting and Drying (AWD) uses a simple perforated field water tube to monitor water depth below the soil surface. Allow water to subside to 15 cm below surface before re-irrigating to 5 cm, except during active flowering when standing moisture should be maintained.",
                ),
                ArticleTranslation(
                    article_id=a1.id,
                    language="te",
                    title="వరిలో తడి-ఆరు (AWD) నీటి యాజమాన్య పద్ధతి",
                    summary="పూత దశ మినహా మిగిలిన దశల్లో 25% వరకు సాగునీటిని ఆదా చేస్తూ బలమైన వేర్లను పెంచే విధానం.",
                    content="వరి పొలంలో రంధ్రాలు కలిగిన ఫీల్డ్ వాటర్ ట్యూబ్‌ను అమర్చి నీటి మట్టాన్ని గమనించాలి. పూత దశలో తప్ప మిగిలిన దశల్లో భూమి ఉపరితలం నుండి 15 సెం.మీ లోతుకు నీరు తగ్గిన తర్వాతే మళ్ళీ 5 సెం.మీ వరకు నీరు పెట్టాలి. దీనివల్ల పిలకలు ఎక్కువగా వస్తాయి మరియు నీరు ఆదా అవుతుంది.",
                ),
                ArticleTranslation(
                    article_id=a2.id,
                    language="en",
                    title="Integrated Pest Management for Cotton Pink Bollworm",
                    summary="Early pheromone trap installation, rosette flower inspection, and ETL-based interventions protect boll quality.",
                    content="Install 4 pheromone traps per acre starting 45 days after sowing. Weekly check 20 green bolls for entry holes or stained lint. Destroy rosette flowers manually and avoid extending the crop past 165 days to break the pest lifecycle.",
                ),
                ArticleTranslation(
                    article_id=a2.id,
                    language="te",
                    title="పత్తిలో గులాబీ రంగు కాయ తొలుచు పురుగు సమగ్ర నివారణ",
                    summary="విత్తిన 45 రోజుల నుండి లింగాకర్షక బుట్టలు మరియు వారాంతపు పరిశీలనతో నాణ్యమైన పత్తి దిగుబడి పొందండి.",
                    content="విత్తిన 45 రోజుల తర్వాత ఎకరాకు 4 లింగాకర్షక బుట్టలు అమర్చాలి. గులాబీ ఆకారపు పూలను గమనించి నాశనం చేయాలి. పంటను 165 రోజులకు మించి పొడిగించకుండా సకాలంలో పంటను ముగించడం ద్వారా పురుగు ఉధృతిని పూర్తిగా తగ్గించవచ్చు.",
                ),
            ])

    db.commit()
