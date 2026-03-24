# Text Classifier/indic_dictionary.py
import re

INDIC_ABUSE_WORDS = {
    # -----------------------------------
    # Hinglish & Romanized Hindi/Marathi
    # -----------------------------------
    "aad", "aand", "bahenchod", "behenchod", "bhenchod", "bhenchodd", "b.c.", "bc", 
    "bakchod", "bakchodd", "bakchodi", "bevda", "bewda", "bevdey", "bewday", "bevakoof", 
    "bevkoof", "bevkuf", "bewakoof", "bewkoof", "bewkuf", "bhadua", "bhaduaa", "bhadva", 
    "bhadvaa", "bhadwa", "bhadwaa", "bhosada", "bhosda", "bhosdaa", "bhosdike", "bhonsdike", 
    "bsdk", "b.s.d.k", "bhosdiki", "bhosdiwala", "bhosdiwale", "bhosadchodal", "bhosadchod", 
    "babbe", "babbey", "bube", "bubey", "bur", "burr", "buurr", "buur", "charsi", "chooche", 
    "choochi", "chuchi", "chod", "chodd", "chudne", "chudney", "chudwa", "chudwaa", 
    "chudwane", "chudwaane", "choot", "chut", "chute", "chutia", "chutiya", "chutiye", 
    "chuttad", "chutad", "dalaal", "dalal", "dalle", "dalley", "fattu", 
    "gadhalund", "gaand", "gand", "gandu", "gandfat", "gandfut", "gandiya", "gandiye", 
    "goo", "gu", "gote", "gotey", "gotte", "haggu", "hagne", "hagney", "harami", 
    "haramjada", "haraamjaada", "haramzyada", "haraamzyaada", "haraamjaade", "haraamzaade", 
    "haraamkhor", "haramkhor", "jhat", "jhaat", "jhaatu", "jhatu", "kutta", "kutte", 
    "kuttey", "kutia", "kutiya", "kuttiya", "kutti", "landi", "landy", "laude", "laudey", 
    "laura", "lora", "lauda", "loda", "lode", "lund", "launda", "lounde", "laundey", 
    "laundi", "loundi", "laundiya", "loundiya", "lulli", 
    "madarchod", "madarchodd", "madarchood", "madarchoot", "madarchut", "m.c.", "mc", 
    "mamme", "mammey", "mut", "mootne", "mutne", "mooth", "muth", "nunni", 
    "nunnu", "paaji", "paji", "pisaab", "pisab", "pkmkb", "porkistan", "raand", "rand", "randi", 
    "randy", "suar", "tatte", "tatti", "tatty",
    
    # Marathi Romanized Additions (Core & Advanced)
    "jhavane", "chodane", "mutane", "veshya", "chinal", "bhadava", "bhadavya", 
    "lavadu", "chuttya", "aijhavadya", "ayajhavadya", "aighalya", "ayaghalya", 
    "lavada", "bulla", "goti", "gotya", "puchchi", "phodari", "phodi", "bocha",
    "aai chi gand", "aai ghalya", "aai javada", "aaichya gavat pay", "aandya", "ai zawlee", 
    "akkar mashi", "aye jhaatu", "ayica dana", "baap jhavadya", "badak zawarya", 
    "behenchot gandichya", "bhadkow", "bhikaar chot", "bin gotyaachya", "bokad chodya", 
    "bulli chokya", "chhinal", "chinaal maichya", "chut marichya", "dukkar chod", 
    "fodri pisaat", "fodricchya", "fokanchidy", "foknicha", "gand khaya", "gand phatli bhenchod", 
    "gandit ghuslo", "gandit pai", "gandoo", "gav zawadi", "hepari", "jhavadya", 
    "kalya gandichya", "kanadal", "khargatya gandicha", "khullya lavdyacchya", "lal gandya", 
    "lauda sandhwa", "laudu", "lavadya", "lavda chok majha", "lingapisat", "maay zavya", 
    "maushi chi gaand", "paadar gandichya", "pachi bota bhundyat", "phodarphatya", 
    "phodree pisat", "pucchi khajvya", "puchi", "puchi premi", "raandichya", "randechya", 
    "shanya lavdyacchya", "shata ki chutney", "shattya", "shebnya", "telkat randi", 
    "tujha aila kutryawani zawin", "tujhi aai takli", "tujhya aaicha gho", "tujhya gaanditla goo", 
    "tuji ai mutli madkyat phala-phala", "tuji aiee chi gaand", "tujya aaicha puchha", 
    "tula kutrya sarkha badadel", "tuza baap dhandewala", "tuzhya aai cha chut madhye munglya", 
    "tuzi aai padli madkyat", "tuzi aai padli tuzya tondat", "tuzua aaichi pucchi viskatli 40 ekrat", 
    "tuzya aai chi phodree", "tuzya aaicha foda", "tuzya aaicha lavda", "tuzya aaichi gand", 
    "tuzya aaichi pucchi", "tuzya aaichya gandit mungya", "tuzya aaichya pucchila chavla kutra", 
    "tuzya aaichya pucchila chavla sap", "tuzya aaila zavla kala kutra", "tuzya aii zavneya tuzya baapla", 
    "tuzya bapacha pay adakla sandasat", "tuzya gaandit paay", "yadzava", "yadzavya", 
    "yeda lavdya", "zavadya", "zavkhor", "zavnya",

    # -----------------------------------
    # Romanized Tamil / Tanglish Additions
    # -----------------------------------
    "aayava ootha alla sunni", "akkula thukki kami di", "alugina papali", 
    "anaathai kaluthai", "arippu edutha kuthi mavale", "arivu ketta koothi", "auvusaari koodi", 
    "avuthu kami", "baadu", "blousei thukkudy", "blue satta maran", "chunni", 
    "enna oombuda elvedutha koodi", "ennoda poola oombuda", "gajak kol", 
    "gotha chunni umbu", "hakka kudi", "kaai adithal", "kaai amuki", "kadiki", 
    "kala viridi", "kalai viridi", "kalati podri", "kandaara oli", "kanji", 
    "karum pundai", "karung kuthi mavale", "kazhudhaiya otha naaye", "keeshan appa", 
    "kena punda", "ki adi", "koodhi", "koodhi payale", "koothi mayir", "koothi nuckie", 
    "kudiya baadu", "kundi", "kundi mudi", "kunja thingira", "kunji payalae", "kusu koodhi", 
    "kuthi kolutha thevdia", "kuthi mudiya thadavi kami di", "kuthia virikira thevdia", 
    "loosu koodhi", "mairu pudungi", "makki punda", "makku koodhi", "mala mattu punda", 
    "malayalathan atha oli", "mayire", "mayiru poodunghi", "mola sappi", "molai", 
    "molaikku naduvule uttu okka", "molaikku naduvule utu olu da", "mollamaari", "monna naaye", 
    "mukree chodho", "munda kalappai", "munni thalai", "muttaa koodhi", "naara koodhi", 
    "naara kudhi pethadha", "nalla thukki kami di nara kuthia", "narum pundai", 
    "nayee soothile un kunji", "neen poranthathunale enakku eenam a pochu", "ngoppana oli", 
    "oakka utta baadu", "oka va", "okkala oli", "okkala ozhi", "okrethu", "oli the bengali", 
    "olmaari", "olu maari", "olutha pundai", "omala okka", "ommala", "ommala okka", "ommale", 
    "ongaka pundek", "ongappan pundai", "oogili", "oomb", "oombu", "oor othe thevidiya", 
    "oor thevidya", "oore otha thevadiya", "otha", "oththa", "paal kudri", "paal pappaali", 
    "paaladanja papali punda", "pacha thevdia", "pae punda", "palavattara thevidiya", 
    "pandi un kunjila addi", "panni soothula currenta vekka", 
    "parapunda maune", "pareh theyvidiya", "paruthesi", "patcha thevidiya", 
    "pavadaiya thukki kami di", "pee thinnu", "pochchu", "pondugan", "poo nakki", 
    "pool payya", "poolu", "poolu aruntha punda mavan", "pottachi bonthule okkuria", 
    "praana kudi", "preshaan", "pudichi nalla umbe", "pullu sappi", "puluthi", "puluthi kami", 
    "puluthi vudu di", "puluthina poola umbudi", "punda mavale", "punda mavanae", "punda vaaya", 
    "pundaa mavane", "pundai", "pundai nakki", "pundai nakku da", "pundaila naai nakka", 
    "pundaye nakku", "pundek leh nandu kadikeh", "saapa naaye", 
    "sadabotti", "sakkilia koodhi", "sandhana thaayoli", "sappi", "selayai thukkudi", "seniyan", 
    "sitak", "somba koodhi", "soora koodhi", "soothe umbe", "soothu", "soothu kula viddu", 
    "soru thunriya illa pee thunriya", "suniye oombu di", "sunni", "sunni oombi aaya koodi", 
    "sunni umbi", "sunniya oombu", "sunniya uruvudi thevdia", "sura punda", 
    "suthu kolutha thatuvani", "thaanoombi thevidiya paiyan", "thaii olee mavane", 
    "thanga thevdia", "tharkuri", "thatuvani kuthi", "thatuvani munda", "thatuvani punda", 
    "thayoli machbhaat", "thenu olukkura punda mavale", "thevadiya mavan", "thevdiya", 
    "thevdiya kuthile thenu paru da", "thevdiya kuthile utta poolu", "thevdiya kuthiya nakku da", 
    "thevdiya paiya", "thevidiya", "thevidiya baadu", "thevidiya paiya", "thevidiya punda", 
    "thevidiyakku porandha punda", "thirutu thevidiya munda", "thonguna mammu naranna koodhi", 
    "thoomiya kudiki", "thoronthu kami di", "thukki kami", "un sooththula en poolu", 
    "un vaila uttu okka", "unga aaya kuthi", "unga aya kudi aluku padi", "ungakkala okka", 
    "vaile utu okka", "vaile vatchuko", "vakkali", "vesai", "viricha kuthi", 
    "virichi kami", "yermai poolu poite chhapeda naye", "yethava",


# bengali
  "aaga", "guuuuuuuu", "amar nunu chat", "ami tumarae khortham", "ashiq",

    "baal bichi", "baal halaidheese", "baba choda rendi", "bai lerh",
    "banchod", "bandii", "bara", "bessha", "bhuski maagi",
    "bichi chara potla", "bodmash", "boga",
    "boga baicha tor mar boonie sirilymu", "boga khaa",
    "boka choda", "bokachoda", "booni", "botla",

    "chagol", "chodna", "chodon boiraagi", "chodon idli",
    "chood", "chudir bhai", "chudir pola",

    "dan-da", "dhon", "dofla hetta",

    "fatly", "fel", "foga", "foon", "foondh",
    "foond fatmoo", "fungi", "futki", "fuun-ga",

    "gooroo", "gorur bachcha", "gud", "gud maranir beta",
    "guundaa",

    "haram jada", "haram jadi", "hauwa",
    "hetta muka ath bori dimo", "hetta", "bodha", "shauwaa",

    "ifrad",

    "kalu", "calou", "kalou", "blackie", "keltu", "kelo",
    "kolo toure", "djimi traore", "kalo hulo",
    "khanki", "khanki chudi magir gude poka",
    "khanki maggi", "khankir chele", "khankir pola",
    "khobis", "goror khobis", "kobis",
    "kuth-tar bachcha", "kuthar bacha",
    "kuththar baiccha", "kuttar bhaccha",
    "kuttar chod", "kuttar gu",

    "laora", "lerr", "lerr kawrar fua",

    "maagi", "maal", "maggir putt",
    "moga choder bacha", "mother chod",
    "muta kuta",

    "nankta kuttar baccha", "nunu",

    "pagol sagol", "pagul", "pasa", "podmarani",

    "sagul", "shauwa", "shuorer baccha",
    "shurur batcha", "suda-sudi",
    "sudaurier furii", "sudaury",
    "suourer bachcha", "suthh-marouny",

    "thor hetta laythum", "thor maa suda",
    "thor maar bothoy kha", "thore astha gao eh sudeh",
    "thumar futki marthum",
    "thumi amar nunu khoa onek mishti",
    "thuuii bandhorr", "thuuii gaadhaa",
    "to-mar ma hetta", "tomar pond marte chai",
    "tor baaf fel khai", "tor bafor boga saat",
    "tor ma amar fell", "tor ma boga cha",
    "tor maa", "tor maa booni nay",
    "tor maa ke chudi", "tor mayere chudi",
    "tor nanire chudi", "tor nunu bouut boro",
    "tor pasha mota", "tu ekta bandar",
    "tur booga sooto", "tur mar booni khaa",
    "tuy ath marros",

    "vogchod",

    #  punjabi
        "alastin",

    "bagul butcha", "bewakoof", "bhen da shola", "bhen da yaar",
    "bhenchod", "bhenchode", "bhonsdu", "bibi di fudi",
    "bindu", "bokki", "bondu", "bund", "bund de",
    "bund friction", "bund mara", "bund marr",

    "chaval", "chitta bander", "kalla bander",
    "chitterchort", "choos mera badaam", "chupa",
    "chuth da gluam", "chutha", "chutiyaa", "chuttiya",

    "dallah", "dhila lan de padiash",

    "fooduu", "fudda daai da", "fuddi hayon da",
    "fudi", "fudi chut", "fudi da tataa",
    "fudi fry karna", "fudi hyounda",

    "gand", "gandu", "ganndu", "gashti", "ghashti",
    "giichi toh fadh ke mrrodh du",

    "haram da", "harami saale", "haramjada",

    "jaa apne braah nu chod laa",

    "kala lulla pi", "kanjar", "kanjari", "kenjer",
    "khadi madi pudi", "khota",
    "kissey kuti ma da puttar", "klatch",
    "kudichod", "kuta", "kutha",
    "kuthay da puthar", "kuthi", "kuti",

    "laan tare mow nee", "lan chat", "lan choos",
    "lauda", "lul", "lula bahonder tup",
    "lula chooshe", "lun", "lun choos",
    "lun chung", "lun kurra how gaya",
    "lun te charrh", "lund", "lund chuss",
    "lunni",

    "ma chod", "ma di podi", "maa-jhouda",
    "maan da yaar", "maanchod", "mamai",
    "mamai chuss", "mamai patta",
    "mango", "mao ni puddi", "matarchod",
    "mau ni yakk",
    "meh tera tueh vich aangliyan devan",
    "meh teri ma de pudi talsa",
    "meh teri ma di fudi de vich soor bharaya",
    "menu zor nal lan mar",
    "mera lan sakht ah",
    "mera lan tera tueh ki paarsi",
    "mera lun choos ta aangly mar",
    "mera lund teri bund de betch",
    "mere lund tey charr ke nach",
    "meri tutti kha",
    "mor bna du tera saliya",
    "mume", "muth maar",

    "nuts ko suck kurrow",

    "pad mar", "pan da yaar", "panchod salaa",
    "penchod", "peshaab", "phen chodtha",
    "poo", "pud", "puddu", "pudhi avandeya",
    "pudi",

    "randi",

    "soor",

    "tatte", "tatte chaude", "tatte fad le mera",
    "tatte fad lo", "tatte hayon da", "taxi",
    "teri bhen dee fuddi mari",
    "teri bhen di ghusi", "teri bund ch lakad",
    "teri bund marni aa",
    "teri fudi wich lul marya",
    "teri ma da ghusa",
    "teri ma di khali phudi",
    "teri ma the fudi",
    "teri maa da fudda",
    "teri maa da posrha",
    "teri maa dai ccholay",
    "teri maa dee tutee swaad ya",
    "teri maa di gandi phuddi",
    "teri maa di koosii kay uppar",
    "teri maa di pudi vich lath",
    "teri maa nu lund",
    "teri maan dee fuddi mari",
    "teri paan dee lund",
    "teri paan di fudi parrne",
    "teri paen nu lan",
    "teri pain dha pahraya hoya phudda",
    "teri pen da pudda",
    "terri ma di fuid parne",

    "topa", "topa te beja",
    "tu bhen da yaar", "tu maan da yaar",
    "tu vich leni daa",
    "tutta", "tuttay",
    # gujarati
      "akbaruddin owaisi", "akkal no othmir", "alloo bhosri chaat",
    "anuj",

    "babhuchak", "bai no bhosdo", "bapu", "bein chod",
    "benchod", "bhadvo", "bhenchod", "bhoot", "bhopa",
    "bhos marina", "bhosad pappu", "bhosdo", "bhosrini",
    "bobla", "bobla vagarni baydi", "bosrichord", "bosrina",
    "buckwass", "budhalal",

    "chablo", "chafu gaan", "chal kotha par", "chichi",
    "chod", "chod ami", "chodhru", "chodkanya", "chodu",
    "chodu bhagat", "choidi rand", "choot marina",
    "chupri lauri", "chutiya",

    "darshil", "dheela lund ni olaad", "divya",

    "eapen",

    "fattu",

    "gaan tari", "gaand ghapli", "gaand ma ghal",
    "gaandina", "gandina", "gand ma ghali de",
    "gand maraav", "gand nu kaanu", "gandi chodina",
    "gandi gaan", "gando", "gando salo",
    "gel ghagharina", "ghant", "ghel chodyo",
    "ghel sappo", "ghelchoydi",

    "halki raand na", "harsh dalal", "harshit",
    "hopa", "huzefa",

    "ibrahim",

    "jaaro", "jhaanth", "jhadhino", "jignesh mevani",

    "kajit dhingra", "karo loro", "kem chho", "kutari",

    "lakhota", "land", "loda", "lodde mari",
    "lowroh", "lukkha loda", "luli",
    "lund bhagat", "lund choos",

    "maa chodi", "maa faadi", "maa ne ghat bhosdina",
    "maajaddha", "maari tatoori ooper bess",
    "maasi chodamno", "madachod", "mandi susee",
    "manik", "mara man no lado", "mari bhosri chaat",
    "me tamari dagree ma me lakri muki de wano che",
    "meri gaan chatt", "mohit", "moht",
    "mota jijah", "moti gaand",

    "nago choido", "nakhodiya", "namuno", "narender modi",

    "pikina", "pim pim", "poom poom",
    "priyanshu", "puchi chod", "puti",

    "raand", "randiyo no raja", "rithvik", "rumana",

    "sali", "salu gutti", "sandas",
    "suwwar jewu dachu",

    "taari bai no aghano", "taari gaand ma dando ghalu",
    "taari ma parasevo tya-reh e tuti kareh che",
    "tara baap ni gaan", "taree gaar ma lowroh",
    "taree ghaar ma doh ladah",
    "tari bosri kaapi karwa", "tari dagri",
    "tari gaand mare karya kutra balada",
    "tari gandayli kari koyli dagri",
    "tari ma by togo",
    "tari ma na bubla sukai-gya",
    "tari ma ne hadi kadhto hathi chode",
    "tari ma ni putti",
    "tari ma no bhosdo chatu",
    "tari ma no poplo",
    "tari ma nu togo",
    "tari maa na babla chusu",
    "tari maa na bhosda ma maro lodo",
    "tari maa na modha ma maro lodo",
    "tari maa na pika",
    "tari maa ne chodu",
    "tari maa ni taturi",
    "tari mai ni gand",
    "tari mani choot ma derka bole",
    "tari mano piko",
    "taro baap tane chadeche",
    "tere ma nu hinta kar",
    "teree maah gaderi",
    "thari ma ne bozro maro loro nakhides",
    "thari ma ni ghaan",
    "tooki buddhi", "tusat",
    "tutelli nirodh no aulad",

    "vaandho", "vaishni", "vevlina",
    # telugu
     "aathu pooku", "aathulu", "aathulu peeku", "aathulu peekutha",
    "aati mokka", "aatu leni mogga", "akka bokka lo naa sulla",
    "akka nee pooku dengutha", "amma pooku ki baanisa",
    "amma pooku lo arati pandu", "aritipandu mogga",
    "attha pooku dengina alludu",

    "bochu", "bosudi",

    "chilipiga thittatam", "chitthu pooka",
    "cutlet etthi guddha lo pettuko",

    "dengithe dayyalu pudatai", "dengu",
    "dhani puku lo erugu", "doola lanja",

    "erri pooka", "erugu",

    "gaadida pichaloda", "gaja madda", "gajji modda",
    "golli cheeku ra kodaka", "golli chekutha lanja",
    "gudda", "gudda naaku", "guddha cheeku",
    "gudha kindha kovvu pattindha",

    "hasta prayogam chai",

    "jinniappa",

    "kammani pooku", "kojja", "kojja munda",
    "konamodda", "kudd da chinchi pagal dengutha",
    "kukka pooka", "kukka sulli",
    "kutha chimpi para dengutha",
    "kuthuru vongudu alludu dhengudu",

    "lafoot lanja", "langa vippavae lanjaa",
    "lanja", "lanja kodka", "lanja munda",
    "lanja pooka", "lanjakodka", "leki puku",

    "malvika", "marmangam", "modda",
    "modda cheeku lanja", "modda kuduvu",
    "modda naaku", "modda notlo petti dengutha",
    "lavada", "daddu", "magatanam",
    "muchchika", "chanu mona",
    "muddy lo velu petuko",

    "naa modda gudu", "ne akka nu denga",
    "ne akkan ma kukka dengha", "ne amma ni denga",
    "ne amma pukkulo naa modda",
    "ne jathini kukka denga",
    "ne mama puku denga",
    "ne notlo naa suli",
    "ne pookula na sulli",
    "nee aali pookulo rampam",
    "nee akkaani dengaa", "nee akkanu denga",
    "nee alini dengaa",
    "nee amma guddani denga",
    "nee amma kuttani denga",
    "nee amma puku lo sulli",
    "nee amma roju na modda cheekuthundi",
    "nee ammani dengaa", "nee ammanu denga",
    "nee ammanu dnegu",
    "nee kooturu ni denga",
    "nee notlo naa sulli",
    "nee payal madhyalo na sulli",
    "nee pellaanni denga",
    "nee pooku chekutha",
    "nee pooku lo na gudda",
    "nee pukulo naa sulli",
    "ni akkani pandulu denga",
    "ni gudha la gudu pedtha",
    "ni pukla na madda",
    "nihar", "banda pooku",
    "ninnu dengutha",
    "nuvvu nee yendipoyina sulli",

    "paaki munda", "pedda salladhi",
    "pichi pukoda", "pichi pukudaana",
    "piyya thinnu", "poi voungu ra",
    "pooku", "pooku pagaldenguta",
    "dimma", "pappa", "bokka",
    "poooku chinchu", "pucci na kodaka",
    "pukku naaku", "puku peka adistha",
    "puthhi",

    "sachinoda", "sallu dengutha",
    "sanalo bochho", "shaata",
    "sravan", "konda verri pooku",
    "sulii", "sulli pattu",

    "teja", "adivi pooku",
    "teja trivikram",
    "thurku valagodtha",

    "vattakai", "vattalu",
    "vedhava", "verri puka",
    "vongo petti dengutha lanja",
    # kannada
     "ammanakeya", "baa nan tunne nekku",
    "baggisi attu", "beeja", "bevarshi",
    "bevarsi", "boLi maga", "bhadya",
    "bosodike", "bullike",

    "chinalike",

    "dagaar", "dagar", "dingri",

    "gt obba kall sooley maga",

    "hadibitti", "hadsike", "hadsu",
    "haivan", "halkat soolimagane",
    "handhi", "high mindri", "dagar",

    "kajoor", "katti tunni",
    "koltogiro tullu", "kothi",
    "kundi haDDako", "kundi nekku",
    "kundyag hako", "kundyag jadiko",
    "kundyaga huLa buLali",
    "kundyaga huLa hako",
    "kusalya",

    "mindana maagne",
    "mole madhya thunne kaisa",

    "naana muskli tooth holage beralu haaku",
    "naanu munde neene hinde attu",
    "namita", "namitha", "namman",
    "nan jhatka kudi", "nan tika nekku baa",
    "nanna autu kudi", "nanna helu tinnu baa",
    "nanna mukli nekku baa",
    "neenu namitha",
    "nima awwana tull",
    "nimm avvana hada",
    "nimm avvana tullaga",
    "nimmavun tullge nayi thunne aaka",
    "nimmavvana keiya",

    "nin ajji shaata", "nin akkan naayi keya",
    "nin aman tulu", "nin amman bosudi na keiya",
    "nin amman thika", "nin amman thul ge benki haaka",
    "nin appan kundyag naayi tunni",
    "nin ayyan", "nin bojja",
    "nin hendra tika nayi mari keya",
    "nin hendruna kaiya",
    "nin makaana keyya",
    "nin mukhli thika hadtini",
    "nin taayin hada", "nin thayi thalmar na keya",
    "nin thayina keya",
    "nin thika ardhu uru baglu aga",
    "nin thikkada nai mari keya",
    "nin thunne nine nekku",
    "nin tika naayi keya",
    "nin tul maka nayi keya",
    "nin tullna keiya",
    "nin yendran keydi aur amman keya",
    "nin yendru jaathi na keya",
    "ninna amma na keya",
    "ninna ayenna keyya",
    "ninna mokke nan makLu uchche huyya",
    "ninna tullige bett ikka",

    "peddhi",

    "raandike",

    "saamanu", "shaata bolusko",
    "shaata hari", "shaata nekku",
    "shaata tari", "shaata thinnu",
    "singri", "soole maga",
    "sooLemaga", "sule", "sulemaga",

    "thale masolu",
    "thika hodi juice kudi",
    "thika muchko", "thika unnu",
    "thikakke benki haaku",
     "thunne unnnu",
    "tika kaisko",
    "tika mucchkonDu right eLu",
    "tullana cheepu", "tullesh",
    "tullu", "tullu harra birri",
    "tunne", "tunni hada",
    "tunni hadko", "tunnian cheepu",
    "tuunyag sudu idhli hakli",

    "yebrashi", "yeno mindri",
    # malayalam
     "aaana kunna", "aan-vedi", "achante andi",
    "achinga kunnan", "adichu poli",
    "ajoli ka thajoli", "ammaudi pootil poocha",
    "ammente pooru", "amminhnha",
    "andi pidiyan", "anna kunna",
    "appi", "appikunna",
    "arjun shambu",
    "arraykku chuttum poorruu ullaval",
    "avaraathi", "avarathi mone",

    "beejam",

    "chaka thalayan", "chalam nakki",
    "chandi", "chathavante andi oombiya",
    "cheekoothi mon", "cheekoothi mone",
    "chokka lingam", "chotta kunnan",
    "chotta tha", "coondi",

    "da patti", "dushtan",

    "eli kunna", "ettukali patti pooran",

    "inchi mola",

    "johninte andi",

    "kaatu poori", "kallel oouuki",
    "kandara oli", "kandi", "kandi theeni",
    "kandu", "kanni", "kanni mola",
    "kara vedi", "karim kunna", "karim pooran",
    "karkkidaka vaanam",
    "katta thayoli", "kazhappu perutha mairan",
    "keepu", "kettal", "kodam nakiii",
    "kolekkeri", "koothara", "koothi",
    "koothichi", "kotham",
    "kotham kalakki", "kotham nakku",
    "koyimani", "kuch",
    "kulamavuka", "kundan",
    "kundaroli poori mone",
    "kundi", "kundi mon",
    "kundi oota", "kundimol",
    "kunji kunnan", "kunna",
    "kunna chappu", "kunna oli",
    "kunna paal", "kunna thayoli",
    "kunna urunji", "kunnappal",
    "kushukk",

    "lick me anea nakaa",

    "mandu", "maratel ooki", "masa",
    "mattanga poore", "matti",
    "mayiradi mon", "mlechan",
    "mola", "moonchikko",
    "mula adi", "mula chappu",
    "mula kashakku", "mula mol",
    "mundachi", "myir", "myre", "myrru",

    "naayi meedan", "naayinte mone",
    "nayinte mone", "nayinte monne",
    "ni urru myre",
    "ninde andi maire",
    "ninte ama koondi ishtima",
    "ninte ammakku vettu nayinte mone",
    "ninte ammaku vetu",
    "ninte ammede tar",
    "ninte ammede kothil",
    "ninte ammede pooru",
    "ninte ammede thenga mairu",
    "ninte appante andi",

    "odu myre", "ookki", "oomban",
    "oombi mon", "oooomb", "ootan",

    "paara pooru", "paareel ookki",
    "pacha tayolli", "pachila pooran",
    "paik keriko myra", "paiku vetti",
    "pala thanthakkundaya thaoli",
    "pallinedayil kanthu",
    "pambara kutichi", "pampara thayoli",
    "panchavarna kunna", "pandi kallan",
    "panniyoli", "para andi oomba",
    "para kutichi", "para thayoli punda mon",
    "parii", "paternal andi",
    "pathala poor", "patti kantachi mone",
    "patti poori mon", "patty theettam",
    "pazhatoli janaki", "pela molichi",
    "pela vedi", "pela vedi kandaroli",
    "petty", "pezhachu pettavan",
    "poda myre", "poda thayoli",
    "podda patti", "pola vettu",
    "poochi", "pooranddi",
    "poore ennayil tenni veetil poda",
    "poori mone", "poorri",
    "pooru", "pooru montha",
    "pootile mathide mon",
    "poottaavi", "poottile mathycurry",
    "poyi ninte kunna oombadaa",
    "poyi oombada",
    "praa thayolli", "puchi",
    "pudti puliyadi", "puh patti",
    "pulayadi monae", "pundachi mone",
    "purusha vedi",

    "rainayude poore",

    "santhosh pandit", "shandan",
    "shukla mughan", "shuklam dheeni",
    "shuklam nakki",

    "takkali pooru", "thaayoli",
    "thabala pooran", "thakara thayoli",
    "thallayoli", "thalleyoli",
    "thayolee", "thayoli",
    "thayoli idli", "theetam",
    "theetta moran", "theettam",
    "theettathel ookki", "thendi",
    "thenga myre", "thenga pooru",
    "thevadichi", "thokolli kalla sami",
    "thukal kunna",

    "umman",

    "vada", "vadam vali",
    "vali", "vayilitto",
    "vedi", "vedi pura",
    "vedi vekkuka",
    "veppatti", "veshya", "veshi",
    "vettukili", "viral iduka",
    "vouvalinu undaya thayoli",
    # -----------------------------------
    # Pure Devanagari (Hindi & Marathi)
    # -----------------------------------
    "आंड़", "आंड", "आँड", "बहनचोद", "बेहेनचोद", "भेनचोद", "बकचोद", "बकचोदी", "बेवड़ा", 
    "बेवड़े", "बेवकूफ", "भड़ुआ", "भड़वा", "भोसड़ा", "भोसड़ीके", "भोसड़ीकी", "भोसड़ीवाला", 
    "भोसड़ीवाले", "भोसरचोदल", "भोसदचोद", "भोसड़ाचोदल", "भोसड़ाचोद", "बब्बे", "बूबे", 
    "बुर", "चरसी", "चूचे", "चूची", "चुची", "चोद", "चुदने", "चुदवा", "चुदवाने", "चूत", 
    "चूतिया", "चुटिया", "चूतिये", "चुत्तड़", "चूत्तड़", "दलाल", "दलले", "फट्टू",  
    "गधालंड", "गांड", "गांडू", "गंडफट", "गंडिया", "गंडिये", "गू", "गोटे",  
    "हग्गू", "हरामी", "हरामजादा", "हरामज़ादा", "हरामजादे", "हरामज़ादे", "हरामखोर", 
    "झाट", "झाटू", "कुत्ता", "कुत्ते", "कुतिया", "कुत्ती", "लेंडी", "लोड़े", "लौड़े", 
    "लौड़ा", "लोड़ा", "लौडा", "लोडा", "लोडे", "लंड", "लौंडा", "लौंडे", "लौंडी", 
    "लौंडिया", "लुल्ली", "मादरचोद", "मादरचूत", "मादरचुत", 
    "मम्मे", "मूत", "मुत", "मूतने", "मुतने", "मूठ", "मुठ", "नुननी", "नुननु", "पाजी", 
    "पिसाब", "पोरकिस्तान", "रांड", "रंडी", "सुअर", 
    "सूअर", "टट्टे", "टट्टी",
    
    # Marathi Devanagari Additions
    "झवणे", "चोदणे", "मुतणे", "वेश्या", "छिनाल", "भडवा", "भडव्या", "गांडू", "लवड़ू", 
    "चुतिया", "चुतिये", "चुत्त्या", "आईझवाड्या", "आयझवाड्या", "आईघाल्या", "आयघाल्या", 
    "बुल्ला", "गोटी", "गोट्या", "पुच्ची", "फोदरी", "फोदी", "बोचा"
}

def contains_indic_abuse(text: str) -> bool:
    """
    Checks if any word in the raw text matches our abuse dictionary.
    Uses word boundaries to prevent false positives.
    """
    text_lower = text.lower()
    
    for bad_word in INDIC_ABUSE_WORDS:
        # Check standard English-alphabet boundaries
        pattern = r'\b' + re.escape(bad_word) + r'\b'
        
        if re.search(pattern, text_lower):
            print(f"🚨 Dictionary Match Found: {bad_word}")
            return True
            
        # Fallback for Devanagari script which doesn't always play nice with \b in Python
        elif bad_word in text_lower and not bad_word.isascii():
            print(f"🚨 Devanagari Match Found: {bad_word}")
            return True
            
    return False