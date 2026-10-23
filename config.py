import os
from dotenv import load_dotenv

load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")

INDEED_EMAIL = os.getenv("INDEED_EMAIL", "")
INDEED_PASSWORD = os.getenv("INDEED_PASSWORD", "")
GULFTALEN_EMAIL = os.getenv("GULFTALEN_EMAIL", "")
GULFTALEN_PASSWORD = os.getenv("GULFTALEN_PASSWORD", "")
NAUKRIGULF_EMAIL = os.getenv("NAUKRIGULF_EMAIL", "")
NAUKRIGULF_PASSWORD = os.getenv("NAUKRIGULF_PASSWORD", "")

OUTPUT_DIR = os.path.expanduser("~/Library/Mobile Documents/com~apple~CloudDocs/JobResults/UAE")
DB_PATH = os.path.expanduser("~/job_agent/job_agent/jobs.db")

# SerpAPI free tier = 100 searches/month. 3/day × 30 days = 90 — stays within limit.
# LinkedIn + Glassdoor (jobspy) run for ALL queries for free.
SERPAPI_QUERIES_PER_RUN = 3

PROFILE = {
    "name": "Gordon McArthur",
    "email": "mad.gordon@gmail.com",
    "phone": "+971 56 322 7276",
    "location": "Dubai, UAE",
    "open_to_locations": ["UAE", "Saudi Arabia", "Qatar", "Europe"],
    "citizenship": ["German (EU Passport)", "South African"],
    "linkedin": "linkedin.com/in/gordonmcarthur",
    "headline": (
        "Regional Business Transformation Executive | Digital Transformation | Strategic Planning | "
        "Operational Excellence | AI-Enabled Business Leadership | Strategic Partnerships | Customer Success"
    ),
    "availability": "Immediate",
    "work_rights": "UAE Employment Visa — transferable; German (EU) and South African citizenship",
    "languages": ["English (Native)", "German (Fluent)", "Afrikaans (Fluent)"],
    "summary": (
        "Regional Business Transformation Executive with 30+ years of international leadership experience "
        "driving business performance and revenue growth across the Middle East and Africa, open to roles "
        "across the UAE, Saudi Arabia, Qatar, and Europe. Proven success leading regional operations, digital "
        "transformation, strategic partnerships, and enterprise technology programmes for globally recognised "
        "organisations including Samsung Electronics, PayJoy, Lenovo/Motorola, Sony Mobile, and Vodacom. "
        "Recognised for building high-performing regional organisations, strengthening strategic customer and "
        "partner relationships, and delivering measurable operational improvements through technology, process "
        "optimisation, and AI-enabled decision-making. Career spans all three sides of the industry: operator "
        "(Vodacom), OEM (Samsung, Sony Mobile/Sony Ericsson, Lenovo/Motorola), and technology platform "
        "(PayJoy). Currently Head of Technical Operations — MENA at Samsung Electronics, Dubai, leading "
        "regional technology operations, IoT and 5G device ecosystems, carrier technical relationships, and "
        "operational analytics across 20+ markets and 40+ operator, OEM, and regulator partnerships. "
        "Account and partnership record: restarted the MTN account for Sony Mobile during global restructure; "
        "grew Cell C to 5% of South African business; relaunched Motorola into four South African operators; "
        "owned operator and distribution partnerships across five African markets at PayJoy (300K+ unit sales "
        "target, team scaled from 2 to 70+). "
        "Digital transformation and programme delivery: led Samsung MENA reporting digitalisation (60% time "
        "reduction via automated BI), designed PayJoy Africa's complete digital operations infrastructure "
        "from scratch (5x volume growth), championed Agile adoption at Lenovo/Motorola. "
        "MBA from Hult International Business School (Dubai, completed 2026), PGP in Data Science & Business "
        "Analytics from McCombs School of Business, UT Austin. Fluent in English, German, and Afrikaans. "
        "Available immediately."
    ),
    "experience": [
        {
            "company": "Samsung Electronics",
            "role": "Head of Technical Operations — MENA",
            "period": "Oct 2022 – Present",
            "location": "Dubai, UAE",
            "bullets": [
                "Own technical operations for 5G, IoT, and smart-device ecosystem across GCC, Levant, and North Africa, with full accountability for regional technical KPIs.",
                "Manage carrier and partner technical relationships across the region — device certification, network compatibility testing, firmware coordination, and GSMA compliance.",
                "Serve as senior technical escalation point for operator and enterprise accounts, translating between HQ engineering and in-market commercial stakeholders.",
                "Led digitalisation of Samsung MENA technical reporting, replacing manual workflows with automated BI dashboards and reducing reporting time by 60%.",
                "Introduced AI-assisted operational analytics — predictive maintenance models and decision frameworks using Python and machine learning techniques.",
                "Represented Samsung at GITEX Global 2022, engaging UAE government digital initiatives and enterprise technology buyers.",
            ],
        },
        {
            "company": "PayJoy",
            "role": "Senior Operations Manager — Africa",
            "period": "Jan 2018 – Oct 2022",
            "location": "Johannesburg, South Africa",
            "bullets": [
                "Owned operator and distribution partner relationships across five markets, spearheading 2G→3G and 3G→4G upgrade strategies across Sub-Saharan Africa.",
                "Managed end-to-end mobile fintech platform operations — IMEI locking APIs, mobile money integrations (M-Pesa, MTN MoMo, Airtel Money), carrier billing APIs, and real-time credit scoring.",
                "Built and scaled cross-border teams from 2 to 40+ direct reports (~70 total headcount) across Nigeria, Kenya, Tanzania, Ghana, and South Africa; achieved 300K+ unit sales target.",
                "Designed and implemented PayJoy Africa's complete digital operations infrastructure from scratch, supporting 5x transaction volume growth.",
                "Applied analytics pipelines for transaction monitoring, default-rate prediction, and operational fault detection, informing global HQ product roadmap decisions.",
            ],
        },
        {
            "company": "Lenovo / Motorola",
            "role": "Head of Product Operations & Portfolio Manager — Africa",
            "period": "May 2017 – May 2018",
            "location": "Johannesburg, South Africa",
            "bullets": [
                "Re-introduced the Motorola brand into South African operators (Vodacom, Telkom Mobile, Cell C, MTN) — identifying, onboarding, and integrating new distributors.",
                "Managed product rollout across West, North, and Southern Africa with technical launches for 5G, VoIP, eSIM, USSD over IMS; ~10 products/year against 300K unit target.",
                "Led full OEM product lifecycle from HQ specification and Android OS alignment through carrier certification and in-market performance analytics.",
                "Delivered technical product briefings to carrier CTOs, enterprise IT buyers, and retail technology decision-makers across Africa.",
                "Championed Agile methodology adoption across product operations, accelerating time-to-market.",
            ],
        },
        {
            "company": "Lenovo / Motorola",
            "role": "Technical Product Manager — SADC",
            "period": "Oct 2016 – May 2017",
            "location": "Southern Africa",
            "bullets": [],
        },
        {
            "company": "Vodacom",
            "role": "Senior Specialist — Portfolio",
            "period": "Aug 2014 – Sep 2016",
            "location": "South Africa",
            "bullets": [
                "Led quarterly device portfolio planning across Sales, Customer Operations, and Technology; aligned Vodacom SA with Vodafone Global strategy across prepaid and post-paid.",
                "Managed OEM vendor relationships from the operator side — direct insight into how vendors are evaluated, ranged, and held accountable by carriers.",
                "Introduced the Vodafone-branded Smart Kicka and Smart Tab 3G — most cost-effective 3.5\" smartphone and 7\" tablet in the South African market.",
            ],
        },
        {
            "company": "Sony Mobile / Sony Ericsson",
            "role": "Launch Execution, Technical Account & Customisation Manager — Africa",
            "period": "Jun 2004 – Jul 2014",
            "location": "South Africa & Sub-Saharan Africa",
            "bullets": [
                "Managed technical account relationships across operator, retail, and internal stakeholders — device lifecycles, regulatory requirements, and product know-how transfer into the region.",
                "Restarted the MTN account for Sony Mobile during global restructure by introducing three new products; grew the Cell C account for Sony Ericsson to 5% of South African business.",
                "Aligned local and global requirements for Vodafone and Vodacom customisation, securing a stronger global listing product mix for the region.",
                "Delivered 10–13 product launches per year across SSA, consistently meeting global launch targets and timelines.",
            ],
        },
        {
            "company": "Vodacom",
            "role": "QA Manager (Vodafone Live) & WASP/VAS Specialist",
            "period": "Jan 2002 – Apr 2006",
            "location": "South Africa",
            "bullets": [
                "Managed Vodafone Live QA team — daily performance checks, weekly/monthly RCT reporting to Vodafone Global, and handset-vendor storyboard compliance across all OEMs.",
                "Managed WASP and VAS accounts, setting up IVR and premium-rated SMS lines and delivering new product development across mobile platforms.",
            ],
        },
    ],
    "education": [
        {
            "institution": "Hult International Business School",
            "degree": "Master of Business Administration (MBA)",
            "field": "Business Administration & Management",
            "period": "2024 – 2026 (Completed)",
        },
        {
            "institution": "McCombs School of Business, UT Austin",
            "degree": "PGP in Data Science & Business Analytics",
            "field": "Data Science & Business Analytics",
            "period": "2019 – 2020",
        },
        {
            "institution": "Shaw Academy",
            "degree": "Advanced Diploma",
            "field": "Leadership & Management",
            "period": "2017",
        },
        {
            "institution": "Damelin",
            "degree": "Marketing Management",
            "field": "Marketing",
            "period": "2004",
        },
        {
            "institution": "Damelin",
            "degree": "Diploma",
            "field": "PC Engineering",
            "period": "1997 – 1998",
        },
    ],
    "skills": [
        "Strategic Planning", "Regional Operations Management", "Business Strategy",
        "Executive Stakeholder Management", "Partner Ecosystem Development", "Revenue Growth",
        "OEM Account Management", "Carrier & Operator Relationship Management",
        "Partner & Distributor Development", "Technical Account Management",
        "Commercial Negotiation", "Stakeholder Management (C-suite to engineering)",
        "Product Sell-in", "Go-to-Market Execution", "Account Recovery & Growth",
        "Mobile Technology (4G LTE, 5G NR, NB-IoT, LTE-M, eSIM, VoLTE, USSD over IMS)",
        "IoT Ecosystem Architecture & Device Management", "IMEI Device Management",
        "VAS/WASP Platforms", "Mobile Fintech & Mobile Money API Integration",
        "OEM Firmware & OS Lifecycle", "GSMA & 3GPP Standards", "Cloud (AWS, Azure)",
        "AI Integration", "Python for Data Analysis & Automation", "Machine Learning",
        "Predictive Analytics & Demand Forecasting", "Business Intelligence & KPI Dashboard Design",
        "Power BI", "Tableau", "SAP", "Salesforce", "AI Tool Integration into Operational Workflows",
        "Technical Operations & Service Management", "Digital Transformation Programme Leadership",
        "Product Portfolio & Lifecycle Management", "Agile & Scrum",
        "Quality Assurance & Technical Standards Governance", "Process Optimization & Automation",
        "Change Management", "Talent Development", "Cross-Functional Collaboration",
        "P&L Management & Budget Governance",
        "MENA, GCC & SSA Regional Operations (20+ markets)",
    ],
    "achievements": [
        "Regional Operations Management: Directed regional technology operations and strategic partnerships across 20+ international markets, supporting enterprise customers, operators, and regulatory bodies throughout the GCC, Levant, and North Africa.",
        "Executive Stakeholder Management: Developed and strengthened long-term executive relationships with 40+ operators, OEMs, and regulators including STC, du, MTN, Vodafone, Zain, Etisalat, TDRA (UAE), and CITC (Saudi Arabia).",
        "MTN Account Recovery (Sony Mobile): Restarted a dormant tier-one operator account during global restructure via three new products.",
        "Cell C Account Build (Sony Ericsson): Grew account from zero to 5% of South African business.",
        "Motorola Brand Relaunch (Lenovo): Re-introduced brand into four South African operators including new distributor onboarding.",
        "Operator Channel Growth (PayJoy): Spearheaded 2G→3G and 3G→4G strategies expanding presence across Sub-Saharan Africa.",
        "AI-Driven Digital Transformation (Samsung MENA): Reduced reporting effort by 60% via AI-assisted analytics and automated BI dashboards across 20+ markets.",
        "Team Leadership & Commercial Growth (PayJoy Africa): Grew cross-border team from 2 to 70+ headcount, supporting US$800K+ recurring revenue and achieving 300K+ unit sales target.",
    ],
    "sectors": [
        "Consumer Electronics", "Mobile Telecommunications", "Fintech & Mobile Finance",
        "IoT & Smart Devices", "Digital Platforms", "VAS & WASP",
        "Enterprise Software", "Cloud Services", "AI & Data Analytics",
    ],
    "certifications": [
        "Certificate in Project Management — Xpert Project Management",
        "X-Sim: Managing by Project Simulation — Xpert",
        "Web & Mobile App Development — Shaw Academy",
        "Vodacom Academy VIP — Product Training, Cellular, VAS, Mobile Office",
        "Professional Tele-sales Techniques — Tack International",
        "John Maeda on Design, Business & Inclusion — LinkedIn Learning (2020)",
    ],
}

# Job search queries — fallback list used if Claude query generation fails.
# Covers all target role categories across the UAE, Saudi Arabia, Qatar, and Europe;
# the dynamic generator distributes across them each run.
SEARCH_QUERIES = [
    # Regional & Executive Leadership
    "Regional Business Transformation Director MENA",
    "Regional Business Transformation Executive GCC",
    "VP Regional Operations Middle East",
    # Technical Operations
    "Head of Technical Operations MENA Dubai",
    "Director Technical Operations IoT 5G UAE",
    "Director Technical Operations Saudi Arabia",
    # Product Management
    "Head of Product Management Mobile Devices MENA",
    "Director Product Management Consumer Electronics UAE",
    # Account Management
    "Senior Account Manager Technology OEM Dubai",
    "Key Account Manager Telecom Mobile UAE",
    "Strategic Account Manager Enterprise Technology MENA",
    # Partnerships & Alliances
    "Partner Manager Mobile Technology UAE Dubai",
    "Alliance Manager Channel Director Telecom MENA",
    "Channel Development Manager Consumer Electronics UAE",
    "Strategic Partnerships Director Saudi Arabia Qatar",
    # Digital Transformation
    "Digital Transformation Manager Technology Dubai",
    "Head of Digital Operations UAE MENA",
    "Head of Digital Transformation Saudi Arabia",
    # Technology & General Management
    "Head of Technology Mobile IoT Dubai",
    "General Manager Technology MENA UAE",
    "Country Manager Mobile Technology Dubai",
    "Country Manager Saudi Arabia",
    "Regional Director Qatar Doha",
    # Project & Programme Delivery
    "Programme Manager Technical Delivery UAE Dubai",
    "Senior Project Manager Digital Transformation MENA",
    "Delivery Manager Technical Operations UAE",
    # Data & Analytics
    "Head of Analytics Technology Operations Dubai",
    "Business Intelligence Manager MENA UAE",
    # Consulting & Solutions
    "Technology Consultant Senior Manager UAE",
    "Management Consultant Technology Transformation MENA",
    "Solutions Sales Manager Technology MENA Dubai",
    # Europe
    "Regional Business Transformation Executive Europe",
    "Director Digital Transformation Germany",
]
