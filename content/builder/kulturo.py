"""python content/builder/kulturo.py content/builder

Writes 90-kulturo.json: the culture and history of Esperanto (docs/GAPS.md,
gap 7), B1-C1. Self-written, no copied text: one reading per topic (series
"kulturo-kaj-historio"), each with its own series of checkable exercises
(fill-in and multiple choice) under it (series_parent). Starting levels are
honest guesses at the middle of B1, B2 or C1; Glicko settles them.

Every date, number and name was checked against the source named in the
comment above its reading (fetched 2026-11-28); a fact no source confirmed was
left out. The literary works are named by title only: no quoted verse."""
import hashlib, json, os, sys

OUT = sys.argv[1]
SELF = "esperanto-kurso.net (konstruanto)"
MID = {"B1": 1500, "B2": 1700, "C1": 1900}
SERIES, LABEL = "kulturo-kaj-historio", "Kulturo kaj historio de Esperanto (B1–C1)"


def place(slug, opts):
    """Correct option first in the source; put it at a fixed, slug-derived index."""
    k = int(hashlib.sha256(slug.encode()).hexdigest(), 16) % len(opts)
    o = opts[1:]
    o.insert(k, opts[0])
    return o, k


items = []
order = 0


def topic(slug, level, title, text, tags, label, exs):
    """A reading and, under it, its exercises (series SLUG-ekz)."""
    global order
    order += 1
    assert "___" not in text
    items.append({"slug": slug, "type": "reading", "rating": MID[level],
                  "content": {"title": title, "text": text.strip()},
                  "tags": ["legado", "kulturo", "historio"] + tags, "source": SELF,
                  "series_slug": SERIES, "series_order": order, "series_label": LABEL})
    series = slug + "-ekz"
    low = text.lower()
    for n, e in enumerate(exs, 1):
        es = f"{series}-{n:02d}"
        if e[0] == "mc":
            _, q, opts = e
            assert 3 <= len(opts) <= 6 and len({o.strip().lower() for o in opts}) == len(opts), es
            o, k = place(es, list(opts))
            c, typ = {"question": q, "options": o, "correct_index": k}, "multiplechoice"
        else:
            _, q, a, hint = e
            assert q.count("___") == 1 and "____" not in q and " " not in a.strip() and a.strip(), es
            if "el la teksto" in hint:
                assert a.lower() in low, (es, a)
            c, typ = {"question": q, "answer": a, "hint": hint}, "fillin"
        items.append({"slug": es, "type": typ, "rating": MID[level] - 40 + (n % 5) * 20, "content": c,
                      "tags": ["kulturo", "kompreno"] + tags + ["plenigi" if typ == "fillin" else "elekti"],
                      "source": SELF, "series_slug": series, "series_order": n,
                      "series_label": "Ekzercoj: " + label, "series_parent": slug})


# ---------------------------------------------------------------- Zamenhof
# Białystok's peoples and their mistrust: Zamenhof's own letter to Borovko
#   (c2-letero-deveno in 10-dokumentoj-kaj-klasikajxoj.json).
# https://en.wikipedia.org/wiki/L._L._Zamenhof (born 15 Dec 1859 Białystok,
#   Russian Empire; ophthalmologist; Lingwe uniwersala finished by 1878;
#   help from his future wife's father; Klara Silbernik)
# https://en.wikipedia.org/wiki/Unua_Libro (26 July 1887, Warsaw, Russian
#   first, Polish/French/German the same year; 40 pages plus cover per https://eo.wikipedia.org/wiki/Unua_Libro
#   (42 in en.wikipedia); 16 rules, 917 roots;
#   Our Father, Genesis, a letter, poems; the promise of ten million; rights
#   renounced; "Esperanto" as the language's name from 1889; Klara's dowry)
topic("kulturo-zamenhof", "B1", "Zamenhof kaj la Unua Libro", """
Ludoviko Lazaro Zamenhof naskiĝis la 15-an de decembro 1859 en Bjalistoko, urbo, kiu tiam apartenis al la Rusa Imperio kaj hodiaŭ troviĝas en Pollando. En la urbo loĝis pluraj popoloj, kiuj parolis malsamajn lingvojn kaj ofte malfidis unu la alian. Jam kiel knabo Zamenhof revis pri komuna lingvo, kiu helpus al la homoj kompreni unu la alian.

Kiel gimnaziano en Varsovio li laboris pri sia projekto, kaj en 1878 li jam havis unuan version. Poste li studis medicinon kaj fariĝis okulkuracisto. La lingvon li tamen ne forgesis: dum jaroj li tradukis kaj verkis en ĝi, por kontroli, ĉu ĝi vere taŭgas por ĉio.

Por presi libron mankis al li mono. Lia estonta bopatro konsilis al li uzi la doton de sia fianĉino, Klara Silbernik, kaj tiel la 26-an de julio 1887 en Varsovio aperis la unua lernolibro, en la rusa lingvo. Zamenhof ne subskribis ĝin per sia nomo, sed per la pseŭdonimo „Doktoro Esperanto“: doktoro, kiu esperas. Post kelkaj jaroj la homoj komencis nomi la lingvon mem „Esperanto“. Ankoraŭ en 1887 aperis eldonoj en la pola, la franca kaj la germana.

Hodiaŭ oni nomas tiun libron simple la Unua Libro. Ĝi estas maldika, ĝi havas nur kvardek paĝojn, sed ĝi enhavas la ĉefan: la alfabeton, gramatikon el dek ses reguloj kaj vortaron de 917 radikoj. Krome estas en ĝi kelkaj tekstoj, ekzemple la preĝo Patro nia, letero kaj poemoj. En la libro troviĝis ankaŭ promesiloj: la leganto subskribu, ke li lernos la lingvon, se dek milionoj da aliaj homoj promesos la samon. Tiom da promesoj neniam venis, sed la lingvo disvastiĝis tamen.

Zamenhof ne volis esti la posedanto de la lingvo. Li rezignis pri ĉiuj rajtoj je ĝi, ĉar ĝi apartenu al ĉiuj.
""", ["zamenhof"], "Zamenhof kaj la Unua Libro", [
    ("mc", "Kie naskiĝis Zamenhof?", ["En Bjalistoko", "En Varsovio", "En Vieno", "En Parizo"]),
    ("mc", "En kiu lingvo aperis la unua eldono de la Unua Libro?", [
        "En la rusa", "En la pola", "En la franca", "En Esperanto mem"]),
    ("mc", "Kion signifas la pseŭdonimo „Doktoro Esperanto“?", [
        "Doktoro, kiu esperas", "Doktoro, kiu lernas lingvojn", "Doktoro el Hispanio", "Doktoro de la okuloj"]),
    ("mc", "Kion promesis tiu, kiu subskribis promesilon el la Unua Libro?", [
        "Lerni la lingvon, se dek milionoj da aliaj homoj promesos la samon",
        "Aĉeti dek ekzemplerojn de la libro", "Instrui la lingvon al siaj infanoj",
        "Traduki unu libron en la novan lingvon"]),
    ("fi", "Zamenhof studis medicinon kaj fariĝis ___.", "okulkuracisto", "vorto el la teksto: kuracisto de la okuloj"),
    ("fi", "La vortaro de la Unua Libro enhavas 917 ___.", "radikojn", "radik-; objekto, pluralo"),
    ("fi", "La popoloj de Bjalistoko ofte ___ unu la alian. (fid-)", "malfidis", "mal- + fid-; pasinteco"),
    ("mc", "Kial Zamenhof rezignis pri ĉiuj rajtoj je la lingvo?", [
        "Ĉar la lingvo apartenu al ĉiuj", "Ĉar li volis vendi ilin al eldonejo",
        "Ĉar la rusa registaro malpermesis la lingvon", "Ĉar li ne plu interesiĝis pri ĝi"]),
])

# ---------------------------------------------------------------- Boulogne and the UK tradition
# https://eo.wikipedia.org/wiki/1-a_Universala_Kongreso_de_Esperanto (August
#   1905, Boulogne-sur-Mer; 688 from 20 countries (Enciklopedio 1933);
#   Alfred Michaux, local lawyer and head of the group; Zamenhof's first
#   public speech in the city theatre; Molière played by 10 actors from 8
#   countries; the declaration accepted)
# https://eo.wikipedia.org/wiki/Universala_Kongreso_de_Esperanto (none in
#   1914 and 1916-1919, nor 1940-1946)
# https://en.wikipedia.org/wiki/World_Esperanto_Congress (1914 Paris
#   cancelled for WWI; 2020/2021 online; 2024 Arusha, the first in Africa)
# The declaration's "nenies propraĵo" and the Fundamento as the one binding
#   base: c1-bulonja-deklaracio in 10-dokumentoj-kaj-klasikajxoj.json.
topic("kulturo-bulonjo", "B1", "La unua kongreso: Bulonjo, 1905", """
Dum la unuaj dek ok jaroj la esperantistoj plejparte skribis leterojn kaj legis gazetojn. Sed ĉu la lingvo funkcius ankaŭ parole, inter homoj el malsamaj landoj? Tion montris la unua Universala Kongreso de Esperanto, en aŭgusto 1905 en Bulonjo-ĉe-Maro, havenurbo en norda Francio. Ĝin organizis Alfred Michaux, advokato kaj estro de la loka Esperanto-grupo.

Venis 688 esperantistoj el dudek landoj. Kaj la lingvo funkciis: ili interparolis kaj komprenis unu la alian sen tradukistoj. En la urba teatro Zamenhof faris sian unuan publikan paroladon. Amatoraj aktoroj prezentis teatraĵojn; en unu el ili ludis dek aktoroj el ok landoj.

La kongreso akceptis ankaŭ gravan dokumenton, la Bulonjan Deklaracion. Ĝi diras, ke Esperanto estas nenies propraĵo, kaj ke la sola deviga bazo de la lingvo estas la libro Fundamento de Esperanto.

De tiam la Universala Kongreso okazas ĉiujare, ĉiam en alia lando. La mondmilitoj interrompis la tradicion: en 1914 kaj de 1916 ĝis 1919, kaj denove de 1940 ĝis 1946, ne okazis kongreso. En 2020 kaj 2021, dum la kronvirusa pandemio, anstataŭ la kongresoj okazis virtualaj kongresoj rete. En 2024 la kongreso okazis en Aruŝo, en Tanzanio: la unuan fojon en Afriko.

Kongreso daŭras proksimume unu semajnon. Estas prelegoj, koncertoj, teatro, ekskursoj kaj kunsidoj de fakaj asocioj. Por multaj partoprenantoj la plej grava afero tamen estas renkonti malnovajn kaj novajn amikojn el la tuta mondo.
""", ["kongreso"], "La unua kongreso", [
    ("mc", "Kie okazis la unua Universala Kongreso?", [
        "En Bulonjo-ĉe-Maro, en Francio", "En Parizo", "En Varsovio", "En Ĝenevo"]),
    ("mc", "Kiu organizis la unuan kongreson?", [
        "Alfred Michaux, advokato kaj estro de la loka grupo", "La franca registaro",
        "La urbestro de Parizo", "Zamenhof kaj lia edzino sole"]),
    ("mc", "Kion montris la kongreso de 1905?", [
        "Ke la lingvo funkcias ankaŭ parole, sen tradukistoj", "Ke Esperanto bezonas tradukistojn",
        "Ke oni povas uzi ĝin nur skribe", "Ke venis pli ol dek mil homoj"]),
    ("mc", "Kial ne okazis kongreso en 1914?", [
        "Pro la Unua Mondmilito", "Pro pandemio", "Ĉar mankis mono", "Ĉar Zamenhof estis malsana"]),
    ("fi", "La sola deviga ___ de la lingvo estas la Fundamento de Esperanto.", "bazo", "vorto el la teksto"),
    ("fi", "En la urba teatro Zamenhof faris sian unuan ___ paroladon.", "publikan", "vorto el la teksto; a-vorto kun -n"),
    ("fi", "De tiam la kongreso okazas ___, ĉiam en alia lando. (jar-)", "ĉiujare", "ĉiu- + jar- + -e"),
    ("fi", "En 2020 kaj 2021 la kongresoj okazis nur ___.", "rete", "vorto el la teksto: per la interreto"),
    ("mc", "Kie okazis la unua Universala Kongreso en Afriko, en 2024?", [
        "En Aruŝo, Tanzanio", "En Kairo, Egiptio", "En Dakaro, Senegalo", "En Lagoso, Niĝerio"]),
])

# ---------------------------------------------------------------- Fundamento and Akademio
# https://en.wikipedia.org/wiki/Fundamento_de_Esperanto (1905; foreword,
#   grammar, exercises, dictionary; made the only binding basis at Boulogne)
# https://eo.wikipedia.org/wiki/Lingva_Komitato (founded at the 1905 congress;
#   its superior commission, the Akademio, in 1908)
# https://en.wikipedia.org/wiki/Akademio_de_Esperanto (1948
#   merged as Akademio de Esperanto; 45 members, nine-year terms, a third
#   elected every three years; keeps the language consistent with the
#   Fundamento; issues the Official Additions)
# Enrich but don't change; a new form beside the old one: the Antaŭparolo
#   itself, c2-fundamento-antauxparolo in 10-dokumentoj-kaj-klasikajxoj.json.
topic("kulturo-fundamento", "B2", "La Fundamento kaj la Akademio", """
Lingvo, kiun neniu ŝtato protektas, facile disfalas en dialektojn: ĉiu grupo ŝanĝas iom, kaj post kelkaj jardekoj oni ne plu komprenas unu la alian. Zamenhof konsciis pri tiu danĝero. En 1905 aperis lia libro Fundamento de Esperanto, kiu havas kvar partojn: antaŭparolon, gramatikon, ekzercaron kaj la Universalan Vortaron. En la sama jaro la Bulonja Deklaracio faris ĝin la sola deviga bazo de la lingvo, en kiu neniu rajtas fari ŝanĝon.

Netuŝebla tamen ne signifas fermita. En la antaŭparolo Zamenhof klarigas, ke oni rajtas riĉigi la lingvon per novaj vortoj, se oni ilin rekomendas kaj ne altrudas. Eĉ se iu formo montriĝus malbona, oni ne forigu ĝin; oni povas proponi novan formon, kiun oni uzu apud la malnova. Tiel la lingvo evoluas, sed la malnovaj libroj restas legeblaj.

Por gardi la unuecon de la lingvo, jam ĉe la unua kongreso, en 1905, estis fondita la Lingva Komitato. En 1908 ĝi ricevis pli altan komisionon, kiun oni nomis Akademio. En 1948, dum ĝenerala reorganizo, ambaŭ kuniĝis en la Akademion de Esperanto.

La Akademio havas 45 membrojn, elektatajn por naŭ jaroj; ĉiun trian jaron oni elektas trionon de ili. Ĝi ne inventas la lingvon: ĝia tasko estas observi, kiel la esperantistoj efektive parolas kaj skribas, kaj gardi, ke la evoluo restu konforma al la Fundamento. De tempo al tempo ĝi publikigas Oficialajn Aldonojn, listojn de vortoj, kiuj per tio fariĝas oficialaj.
""", ["fundamento", "akademio"], "La Fundamento kaj la Akademio", [
    ("mc", "Kiu el ĉi tiuj NE estas parto de la Fundamento de Esperanto?", [
        "Vortaro de fakaj terminoj", "La antaŭparolo", "La ekzercaro", "La Universala Vortaro"]),
    ("mc", "Kion permesas la antaŭparolo de la Fundamento?", [
        "Riĉigi la lingvon per novaj vortoj, rekomendataj kaj ne altrudataj",
        "Ŝanĝi la gramatikajn regulojn, se la plimulto volas",
        "Forigi vortojn, kiuj montriĝis malbonaj", "Nenion: la lingvo devas resti tute fermita"]),
    ("mc", "Kial lingvo sen ŝtata protekto bezonas fiksitan bazon, laŭ la teksto?", [
        "Ĉar alie ĝi facile disfalas en dialektojn", "Ĉar alie neniu lernus ĝin en lernejoj",
        "Ĉar la registaroj postulas tion", "Ĉar alie ĝi ne havus vortaron"]),
    ("mc", "Kio okazis en 1948?", [
        "La Lingva Komitato kaj ĝia Akademio kuniĝis en la Akademion de Esperanto",
        "Aperis la Fundamento de Esperanto", "Zamenhof fondis la Lingvan Komitaton",
        "La Akademio publikigis la Unuan Libron"]),
    ("fi", "Oni rajtas ___ la lingvon per novaj vortoj. (riĉ-)", "riĉigi", "riĉ- + -ig-; i-formo"),
    ("fi", "La Fundamento estas ___: neniu rajtas ŝanĝi ĝin. (tuŝ-)", "netuŝebla", "ne- + tuŝ- + -ebl-; a-vorto"),
    ("fi", "Ĉiun trian jaron oni elektas ___ de la membroj de la Akademio.", "trionon", "tri- + -on-; objekto"),
    ("fi", "Novajn vortojn oni rekomendu, sed ne ___. (trud-)", "altrudu", "al- + trud-; u-modo"),
    ("mc", "Kio estas la tasko de la Akademio laŭ la teksto?", [
        "Observi la efektivan uzadon kaj gardi, ke la evoluo restu konforma al la Fundamento",
        "Inventi la plej multajn novajn vortojn de la lingvo",
        "Verki novan Fundamenton ĉiujn naŭ jarojn", "Organizi la Universalajn Kongresojn"]),
])

# ---------------------------------------------------------------- UEA and TEJO
# https://en.wikipedia.org/wiki/Universal_Esperanto_Association (1908, Hector
#   Hodler and others, Geneva; delegitoj collected fees and represented local
#   members, a ĉefdelegito for a country; Rotterdam from Heronsgate in the
#   1950s; magazine Esperanto: Berthelot 1905, Hodler 1907, UEA's 1908;
#   relations with the UN; 2015: 5,501 individual members in 121 countries;
#   organises the World Congress since the 1920s)
# https://en.wikipedia.org/wiki/TEJO (14 Aug 1938, Groet; youth section of UEA
#   since 1956; Kontakto since 1963; IJK yearly, the first in Groet 1938;
#   publishes Pasporta Servo)
topic("kulturo-uea-tejo", "B2", "UEA kaj TEJO", """
En 1908 la svisa ĵurnalisto Hector Hodler kaj liaj kunlaborantoj fondis en Ĝenevo la Universalan Esperanto-Asocion, mallonge UEA. Hodler jam de 1907 eldonis la revuon Esperanto, kiun Paul Berthelot fondis en 1905. En 1908 ĝi fariĝis la oficiala organo de la nova asocio, kaj ĝi aperas ĝis hodiaŭ.

La forto de UEA estis ĝia reto de delegitoj. En multaj urboj loka esperantisto fariĝis delegito: li kolektis la kotizojn de la membroj, sendis ilin al la centro kaj reprezentis la lokajn membrojn. Ĉefdelegito faris la samon por tuta lando. Tiel eĉ malgranda grupo en malproksima urbo havis rektan ligon kun la mondo.

Unue la sidejo de UEA estis en Ĝenevo. Post kelkaj jaroj en Anglio ĝi translokiĝis en la 1950-aj jaroj al Roterdamo, en Nederlando, kie ĝi troviĝas ankoraŭ hodiaŭ. UEA organizas la Universalajn Kongresojn kaj havas oficialajn rilatojn kun la Unuiĝintaj Nacioj. Ĉirkaŭ 2015 ĝi havis 5501 individuajn membrojn en 121 landoj.

La junuloj havas propran organizon: TEJO, la Tutmonda Esperantista Junulara Organizo. Ĝi estis fondita la 14-an de aŭgusto 1938 en Groet, en Nederlando, kaj en 1956 ĝi fariĝis la junulara sekcio de UEA. Ĉiujare TEJO organizas la Internacian Junularan Kongreson (IJK): semajnon da koncertoj, prelegoj kaj ekskursoj, ĉiufoje en alia loko. Ĝi eldonas ankaŭ la revuon Kontakto kaj la gastigan reton Pasporta Servo.
""", ["movado", "uea", "tejo"], "UEA kaj TEJO", [
    ("mc", "Kiu fondis UEA-n kune kun aliaj, kaj kie?", [
        "Hector Hodler, en Ĝenevo", "Zamenhof, en Varsovio", "Paul Berthelot, en Parizo",
        "Alfred Michaux, en Bulonjo-ĉe-Maro"]),
    ("mc", "Kion faris delegito de UEA laŭ la teksto?", [
        "Li kolektis la kotizojn de la lokaj membroj, sendis ilin al la centro kaj reprezentis la membrojn",
        "Li tradukis la revuon Esperanto en sian lingvon", "Li elektis la membrojn de la Akademio",
        "Li gvidis la Universalan Kongreson en sia lando"]),
    ("mc", "Kie troviĝas la sidejo de UEA hodiaŭ?", [
        "En Roterdamo", "En Ĝenevo", "En Londono", "En Groet"]),
    ("mc", "Kio estas TEJO?", [
        "La junulara organizo de la movado, ekde 1956 la junulara sekcio de UEA",
        "La revuo de UEA", "La kongreso de la junuloj", "La lingva instanco de Esperanto"]),
    ("fi", "Ĉefdelegito faris la samon por tuta ___.", "lando", "vorto el la teksto"),
    ("fi", "En 1956 TEJO fariĝis la junulara ___ de UEA.", "sekcio", "vorto el la teksto"),
    ("fi", "La sidejo de UEA ___ en la 1950-aj jaroj al Roterdamo. (lok-)", "translokiĝis", "trans- + lok- + -iĝ-; pasinteco"),
    ("fi", "Li kolektis la ___ de la membroj kaj sendis ilin al la centro.", "kotizojn", "kotiz-; objekto, pluralo"),
    ("mc", "Kion signifas la mallongigo IJK?", [
        "Internacia Junulara Kongreso", "Internacia Juna Komitato",
        "Instituto por Junulara Kulturo", "Internacia Junulara Kontakto"]),
])

# ---------------------------------------------------------------- persecution
# https://en.wikipedia.org/wiki/Esperanto (Mein Kampf: a language an
#   international Jewish conspiracy could use; 1937, the Great Purge, Stalin
#   reversed Soviet policy; speakers executed, exiled or held; dangerous to
#   use it until the end of the Stalin era)
# https://libcom.org/article/esperanto-banned-70-years-ago (after Lins, La
#   danĝera lingvo: workers' groups suppressed March-December 1933, assets
#   confiscated; 17 May 1935 Rust bans it in German schools; June 1936 the
#   end of the associations). Who dissolved the German Esperanto
#   Association is disputed (libcom/Lins: itself, after Himmler's decree;
#   https://de.wikipedia.org/wiki/Deutscher_Esperanto-Bund: the police
#   dissolved the last associations), so only the common ground is told.
# https://en.wikipedia.org/wiki/Adam_Zamenhof (arrested 1 Oct 1939, killed at
#   Palmiry 29 Jan 1940); https://en.wikipedia.org/wiki/Lidia_Zamenhof
#   (Bahá'í, taught the Cseh method in many countries, killed at Treblinka
#   after summer 1942); https://en.wikipedia.org/wiki/L._L._Zamenhof (both
#   daughters, Zofia and Lidia, at Treblinka)
# https://eo.wikipedia.org/wiki/Ernest_Drezen (SEU's general secretary and
#   steady leader from its founding in 1921; en.wikipedia says president);
# https://en.wikipedia.org/wiki/Ernest_Drezen ( arrested 17 Apr 1937; shot 27 Oct 1937; rehabilitated 1957)
# https://eo.wikipedia.org/wiki/Sovetrespublikara_Esperantista_Unio (the name;
#   vanished in the Great Purge, most of its leaders killed or imprisoned)
# Ulrich Lins, La danĝera lingvo (English: Dangerous Language, Palgrave 2016).
topic("kulturo-persekutoj", "C1", "La danĝera lingvo: Esperanto sub Hitler kaj Stalin", """
Lingvo, kiu celas transponti la limojn inter la popoloj, ne povis plaĉi al reĝimoj, kiuj nutris sin per suspekto kaj malamo. En la 1930-aj jaroj du el la plej potencaj diktatoroj de la jarcento, Hitler kaj Stalin, traktis Esperanton kiel danĝeron.

Jam en Mein Kampf Hitler nomis Esperanton lingvo, kiun povus uzi supozata tutmonda juda konspiro; ne hazarde, ĉar ĝia aŭtoro estis judo. Post la nazia ekregado oni unue subpremis la laboristajn Esperanto-asociojn: inter marto kaj decembro 1933 la polico konfiskis ilian havaĵon. La 17-an de majo 1935 la ministro Bernhard Rust malpermesis instrui Esperanton en la germanaj lernejoj. En junio 1936, post ordono de la polico, ĉesis ekzisti la lastaj Esperanto-asocioj en Germanio.

La plej kruela sorto trafis la familion de Zamenhof. Lia filo Adam, okulkuracisto kiel la patro, estis arestita en oktobro 1939 kaj murdita en januaro 1940 en Palmiry, apud Varsovio. Ambaŭ filinoj, Zofia kaj Lidia, pereis en la ekstermejo Treblinka. Lidia, bahaanino, antaŭe instruis Esperanton en multaj landoj.

En Sovetunio la ŝanĝo venis subite. Dum la 1920-aj jaroj la Sovetrespublikara Esperantista Unio (SEU) povis labori libere. Sed en 1937, dum la Granda Purigo, Stalin tute renversis la politikon. Ernest Drezen, kiu gvidis la union kiel ĝenerala sekretario ekde ĝia fondiĝo en 1921, estis arestita la 17-an de aprilo 1937 kaj pafmortigita la 27-an de oktobro de la sama jaro. La plej multaj gvidantoj de SEU estis mortigitaj aŭ enprizonigitaj, kaj la unio malaperis. Ĝis la fino de la stalina epoko estis danĝere uzi Esperanton en Sovetunio; nur en 1957 la ŝtato rehabilitis Drezen.

La historiisto Ulrich Lins priskribis tiun periodon en sia libro La danĝera lingvo. La titolo resumas la paradokson: lingvo sen armeo kaj sen ŝtato timigis du totalismajn reĝimojn, ĝuste ĉar ĝi ebligis al ordinaraj homoj paroli trans la limoj.
""", ["persekutoj", "dudeka-jarcento"], "Esperanto sub Hitler kaj Stalin", [
    ("mc", "Kiujn Esperanto-asociojn la nazioj subpremis unue, en 1933?", [
        "La laboristajn", "La katolikajn", "La studentajn", "La Germanan Esperanto-Asocion"]),
    ("mc", "Kion malpermesis la ministro Bernhard Rust en majo 1935?", [
        "Instrui Esperanton en la germanaj lernejoj", "Ĉian uzon de Esperanto, ankaŭ private",
        "Vojaĝi al la Universalaj Kongresoj", "Presi librojn en Esperanto"]),
    ("mc", "Kio okazis al Ernest Drezen?", [
        "Li estis arestita kaj pafmortigita en 1937, kaj rehabilitita en 1957",
        "Li fuĝis eksterlanden en 1937", "Li fariĝis prezidanto de UEA",
        "Li estis liberigita post la morto de Stalin kaj gvidis SEU denove"]),
    ("mc", "Kian paradokson esprimas la titolo „La danĝera lingvo“ laŭ la teksto?", [
        "Ke lingvo sen armeo kaj sen ŝtato timigis du potencajn reĝimojn",
        "Ke Esperanto estis uzata de spionoj", "Ke la lingvo estas malfacile lernebla",
        "Ke la esperantistoj mem estis perfortaj"]),
    ("fi", "Post la nazia ___ en 1933 oni unue subpremis la laboristajn asociojn.", "ekregado", "vorto el la teksto: la komenco de ilia regado"),
    ("fi", "En junio 1936 ĉesis ___ la lastaj Esperanto-asocioj en Germanio.", "ekzisti", "vorto el la teksto; i-formo"),
    ("fi", "Nur en 1957 la ŝtato ___ Drezen: ĝi oficiale deklaris lin senkulpa. (rehabilit-)", "rehabilitis", "pasinteco"),
    ("fi", "Ambaŭ filinoj de Zamenhof pereis en la ___ Treblinka.", "ekstermejo", "vorto el la teksto: loko, kie oni amase mortigis homojn"),
    ("mc", "Kiu frazo plej bone resumas la sovetian parton de la teksto?", [
        "Post jaroj de libera laboro, la Granda Purigo de 1937 detruis la sovetian Esperanto-movadon",
        "Stalin ĉiam subtenis Esperanton", "Sovetunio malpermesis Esperanton jam en 1921",
        "La sovetiaj esperantistoj estis persekutataj nur post 1957"]),
])

# ---------------------------------------------------------------- UNESCO 1954 and 1985
# https://en.wikipedia.org/wiki/Montevideo_Resolution (10 Dec 1954, 8th
#   session of the General Conference, Montevideo; notes the results in
#   international intellectual relations and the rapprochement of peoples,
#   in line with UNESCO's aims; several member states ready to teach it;
#   the Director-General to follow it and cooperate with UEA; Ivo Lapenna's
#   long campaign; the international petition (8C/PRG/3), no count given)
# https://mesg2012.blogspot.com/2014/04/unesco_20.html (both texts, from
#   unesdoc 114586e and 068427e: 1985 Sofia, 8 Nov, the centenary; invites
#   member states to mark it, NGOs to join)
# https://en.wikipedia.org/wiki/Ivo_Lapenna (law professor; UEA president
#   1964-1974; the driving force behind the resolution)
topic("kulturo-unesko", "C1", "Unesko kaj Esperanto: 1954 kaj 1985", """
La 10-an de decembro 1954 la Ĝenerala Konferenco de Unesko, kunveninta por sia oka sesio en Montevideo, akceptis rezolucion pri Esperanto. La rezolucio notas la rezultojn, kiujn Esperanto atingis en la internaciaj intelektaj interŝanĝoj kaj en la proksimigo de la popoloj, kaj konstatas, ke tiuj rezultoj kongruas kun la celoj kaj idealoj de Unesko. Ĝi mencias, ke pluraj membroŝtatoj pretas instrui la lingvon, kaj rajtigas la Ĝeneralan Direktoron sekvi la evoluon de Esperanto en edukado, scienco kaj kulturo kaj kunlabori kun UEA pri aferoj, kiuj koncernas ambaŭ organizojn.

La rezolucio ne venis per si mem. Ĝi estis la rezulto de longa kampanjo, kies motoro estis la jura profesoro Ivo Lapenna, poste prezidanto de UEA de 1964 ĝis 1974. La konferenco havis antaŭ si ankaŭ raporton de la Ĝenerala Direktoro pri internacia peticio favore al Esperanto.

Gravas legi atente, kion la teksto diras kaj kion ne. Ĝi ne faris Esperanton oficiala lingvo de Unesko, kaj ĝi ne devigis la ŝtatojn instrui ĝin. Ĝi estis agnosko: la ĉefa kultura organizo de Unuiĝintaj Nacioj konstatis, ke la lingvo servas al la samaj celoj kiel ĝi mem. Por movado, kiu malpli ol dudek jarojn pli frue estis persekutata en pluraj landoj, tio ne estis malgrava.

Pli ol tridek jarojn poste, la 8-an de novembro 1985 en Sofio, Unesko denove okupiĝis pri Esperanto, ĉi-foje okaze de ĝia centjariĝo. La dua rezolucio gratulas la movadon, petas la Ĝeneralan Direktoron plu atente sekvi la evoluon de la lingvo, invitas la membroŝtatojn marki la jubileon per taŭgaj aranĝoj kaj rekomendas, ke ankaŭ neregistaraj organizoj partoprenu en la festado.
""", ["unesko", "dudeka-jarcento"], "Unesko kaj Esperanto", [
    ("mc", "Kie Unesko akceptis sian unuan rezolucion pri Esperanto?", [
        "En Montevideo", "En Sofio", "En Parizo", "En Novjorko"]),
    ("mc", "Kion la rezolucio de 1954 NE faris?", [
        "Ĝi ne faris Esperanton oficiala lingvo de Unesko",
        "Ĝi ne notis la rezultojn de Esperanto en la intelektaj interŝanĝoj",
        "Ĝi ne rajtigis la Ĝeneralan Direktoron kunlabori kun UEA",
        "Ĝi ne konstatis kongruon kun la celoj de Unesko"]),
    ("mc", "Kiu estis la motoro de la kampanjo, kiu kondukis al la rezolucio de 1954?", [
        "Ivo Lapenna", "Hector Hodler", "Ernest Drezen", "Alfred Michaux"]),
    ("mc", "Kial Unesko okupiĝis pri Esperanto en 1985?", [
        "Okaze de la centjariĝo de la lingvo", "Ĉar Esperanto fariĝis oficiala lingvo de Bulgario",
        "Ĉar UEA translokiĝis al Sofio", "Por nuligi la rezolucion de 1954"]),
    ("fi", "La rezultoj de Esperanto ___ kun la celoj kaj idealoj de Unesko.", "kongruas", "vorto el la teksto; nuno"),
    ("fi", "La rezolucio ___ la Ĝeneralan Direktoron kunlabori kun UEA: ĝi donis al li la rajton. (rajt-)", "rajtigis", "rajt- + -ig-; pasinteco"),
    ("fi", "La rezolucio de 1954 ne estis devigo, sed ___: konstato de la valoro de la lingvo.", "agnosko", "vorto el la teksto"),
    ("fi", "La rezolucio de 1954 estis la rezulto de longa ___, kiun gvidis Ivo Lapenna.", "kampanjo", "vorto el la teksto"),
    ("mc", "Kion la rezolucio de 1985 rekomendas al la neregistaraj organizoj?", [
        "Partopreni en la festado de la centjariĝo", "Uzi Esperanton kiel sian solan laborlingvon",
        "Subskribi peticion por Esperanto", "Instrui Esperanton al ĉiuj siaj membroj"]),
])

# ---------------------------------------------------------------- original literature
# https://en.wikipedia.org/wiki/K%C3%A1lm%C3%A1n_Kalocsay (1891-1976;
#   physician; Streĉita kordo 1931; Parnasa gvidlibro with Waringhien 1932;
#   Literatura Mondo and the Budapest school, 1920s-30s; Inferno, The Tragedy
#   of Man)
# https://en.wikipedia.org/wiki/Julio_Baghy (1891-1967; actor; six years a
#   prisoner of war in Siberia, taught Esperanto there; Viktimoj 1925, Sur
#   sanga tero 1933; motto "Homeco estas plej alta idealismo")
# https://en.wikipedia.org/wiki/Raymond_Schwartz (1894-1973; worked at a
#   large Paris bank; La Verda Kato in Montmartre, December 1920; puns; Kiel
#   akvo de l' rivero 1963, partly autobiographical)
# https://en.wikipedia.org/wiki/William_Auld (1924-2006; born in Erith,
#   England, lived in Scotland; La infana raso 1956; Akademio president
#   1979-1983; nominated for the Nobel Prize in Literature 1999, 2004, 2006,
#   the first for works in Esperanto)
# Zamenhof's Hamlet: docs/GAPS.md (Wikisource).
topic("kulturo-literaturo", "C1", "Originala literaturo", """
Jam de la komenco Esperanto havis tradukojn; Zamenhof mem tradukis, ekzemple, Hamleton. Sed lingvo vere vivas nur, kiam oni ankaŭ verkas en ĝi originale. Inter la du mondmilitoj aperis generacio de verkistoj, kiuj pruvis, ke Esperanto taŭgas por arto de alta nivelo.

Centro de tiu evoluo estis Budapeŝto, kie aperis la revuo Literatura Mondo. Ĉirkaŭ ĝi kolektiĝis en la 1920-aj kaj 1930-aj jaroj grupo de verkistoj, kiun oni poste nomis la Budapeŝta skolo. La revuon gvidis Kálmán Kalocsay (1891–1976), laŭ profesio kuracisto. Lian poemaron Streĉita kordo (1931) multaj ankoraŭ hodiaŭ rigardas kiel unu el la plej bonaj en la lingvo. Kune kun Gaston Waringhien li verkis Parnasan gvidlibron (1932), verkon pri poetiko, kaj li tradukis interalie la Inferon de Dante kaj La tragedion de l' homo de Imre Madách.

Lia samaĝulo Julio Baghy (1891–1967) estis aktoro. Dum la Unua Mondmilito li pasigis ses jarojn kiel militkaptito en Siberio, kie li instruis Esperanton al aliaj kaptitoj. El tiu sperto naskiĝis liaj romanoj Viktimoj (1925) kaj Sur sanga tero (1933). Lia devizo estis „Homeco estas plej alta idealismo“.

En Parizo Raymond Schwartz (1894–1973), kiu laboris en granda banko, montris, ke Esperanto scipovas ankaŭ ridigi. En 1920 li fondis en Montmartre la kabaredon La Verda Kato, kaj li verkis humurajn tekstojn plenajn de vortludoj. Lia ĉefverko tamen estas serioza: la parte aŭtobiografia romano Kiel akvo de l' rivero (1963).

Post la Dua Mondmilito elstaris William Auld (1924–2006), naskita en Anglio kaj loĝinta en Skotlando. Lia longa poemo La infana raso (1956) meditas pri la loko de la homaro en la tempo kaj en la kosmo. Auld prezidis la Akademion de Esperanto de 1979 ĝis 1983, kaj en 1999, 2004 kaj 2006 li estis proponita por la Nobel-premio pri literaturo: la unua homo proponita pro verkoj en Esperanto.
""", ["literaturo"], "Originala literaturo", [
    ("mc", "Kie aperis la revuo Literatura Mondo?", ["En Budapeŝto", "En Parizo", "En Varsovio", "En Glasgovo"]),
    ("mc", "Pri kio rakontas la romanoj Viktimoj kaj Sur sanga tero?", [
        "Pri la militkaptiteco en Siberio", "Pri la vivo en Montmartre",
        "Pri la loko de la homaro en la kosmo", "Pri la unua kongreso en Bulonjo"]),
    ("mc", "Kiu fondis la kabaredon La Verda Kato?", [
        "Raymond Schwartz", "Julio Baghy", "Kálmán Kalocsay", "William Auld"]),
    ("mc", "Kiu verkis La infanan rason?", ["William Auld", "Kálmán Kalocsay", "Julio Baghy", "Raymond Schwartz"]),
    ("mc", "Per kio William Auld estis la unua inter la esperantistaj verkistoj?", [
        "Li estis la unua proponita por la Nobel-premio pri literaturo pro verkoj en Esperanto",
        "Li estis la unua, kiu verkis romanon en Esperanto",
        "Li fondis la unuan Esperanto-revuon", "Li tradukis la unuan dramon en Esperanton"]),
    ("fi", "Ĉirkaŭ la revuo kolektiĝis grupo de verkistoj, kiun oni poste nomis la Budapeŝta ___.", "skolo", "vorto el la teksto"),
    ("fi", "Baghy pasigis ses jarojn kiel ___ en Siberio.", "militkaptito", "vorto el la teksto: soldato, kiun la malamiko kaptis kaj tenas"),
    ("fi", "Schwartz montris, ke Esperanto scipovas ankaŭ ___: liaj tekstoj amuzas la legantojn. (rid-)", "ridigi", "rid- + -ig-; i-formo"),
    ("fi", "La romano Kiel akvo de l' rivero estas parte ___: la aŭtoro rakontas pri sia propra vivo.", "aŭtobiografia", "vorto el la teksto; a-vorto"),
])

# ---------------------------------------------------------------- music and travel
# https://eo.wikipedia.org/wiki/Vinilkosmo (10 May 1990, Floréal Martorell,
#   Donneville near Toulouse; label and distributor of Esperanto music;
#   vinilkosmo-mp3.com from June 2009 for virtual albums)
# https://eo.wikipedia.org/wiki/Pasporta_Servo (idea 1966, Argentina; the
#   service from 1974; free hosting; published by TEJO; Pasporta Servo 2.0
#   online from March 2009; 974 hosts in 81 countries in 2017)
topic("kulturo-muziko-vojagxoj", "B1", "Muziko kaj vojaĝoj", """
Esperanto ne estas nur lingvo de libroj kaj kongresoj. Ĝi havas ankaŭ sian muzikon. En 1990 Floréal Martorell fondis Vinilkosmon en Donneville, apud Tuluzo, en suda Francio. Vinilkosmo estas eldonejo kaj vendejo de Esperanto-muziko: ĝi eldonas proprajn albumojn kaj vendas ankaŭ albumojn de aliaj eldonejoj. Ekde 2009 oni povas aĉeti ĝiajn albumojn ankaŭ rete, kiel elŝuteblajn dosierojn.

Kaj kiu volas vojaĝi, tiu povas uzi Pasportan Servon. Ĝi estas listo de esperantistoj, kiuj senpage gastigas aliajn esperantistojn en sia hejmo. La ideo naskiĝis en 1966 en Argentino, kaj la servo mem komencis funkcii en 1974. Hodiaŭ ĝin eldonas TEJO, la junulara organizo de la movado, kaj ekde 2009 ĝi funkcias ankaŭ kiel retejo. En 2017 ĝi havis 974 gastigantojn en 81 landoj.

La principo estas simpla: la gasto ne pagas per mono, sed per konversacio. Oni renkontas homojn, ne nur vidindaĵojn, kaj la lingvo, kiun oni lernis el libroj, subite fariĝas viva.
""", ["muziko", "vojaĝi"], "Muziko kaj vojaĝoj", [
    ("mc", "Kio estas Vinilkosmo?", [
        "Eldonejo kaj vendejo de Esperanto-muziko", "Radiostacio en Tuluzo",
        "Muzika festivalo en Argentino", "Gastiga reto por vojaĝantoj"]),
    ("mc", "Kiom kostas tranokti ĉe gastiganto de Pasporta Servo?", [
        "Nenion: oni gastigas senpage", "Dek eŭrojn por nokto",
        "Tiom, kiom en hotelo", "Oni pagas al TEJO, ne al la gastiganto"]),
    ("mc", "Kie naskiĝis la ideo de Pasporta Servo?", [
        "En Argentino", "En Francio", "En Nederlando", "En Brazilo"]),
    ("mc", "Kiu eldonas Pasportan Servon hodiaŭ?", [
        "TEJO", "Vinilkosmo", "La Akademio de Esperanto", "La franca registaro"]),
    ("fi", "La gasto ne pagas per mono, sed per ___.", "konversacio", "vorto el la teksto"),
    ("fi", "Ekde 2009 oni povas aĉeti la albumojn kiel ___ dosierojn. (ŝut-)", "elŝuteblajn", "el- + ŝut- + -ebl-; a-vorto, pluralo kun -n"),
    ("fi", "Esperantistoj, kiuj akceptas gastojn en sia hejmo, estas ___.", "gastigantoj", "gast- + -ig- + -ant-; pluralo"),
    ("fi", "Oni renkontas homojn, ne nur ___ — belajn lokojn, kiujn indas vidi.", "vidindaĵojn", "vid- + -ind- + -aĵ-; objekto, pluralo"),
])

# ---------------------------------------------------------------- Brazil and China
# https://en.wikipedia.org/wiki/Brazilian_Spiritist_Federation (founded 1884;
#   a free Esperanto course in 1912; an Esperanto department in 1936; The
#   Spirits' Book in Esperanto in 1946)
# David Pardue, Esperantologio / Esperanto Studies 2 (2001),
#   https://tempa.bitarkivo.org/gazetoj/EsperantologioEsperantoStudies/207pardue.pdf
#   (spiritists took Esperanto up against language barriers)
# https://eo.wikipedia.org/wiki/El_Popola_%C4%88inio (since 1950; a monthly
#   paper magazine until 2000; now a news site with articles and videos)
# https://en.wikipedia.org/wiki/World_Esperanto_Congress (Brasília 1981,
#   1,749; Fortaleza 2002, 1,484; Beijing 1986, 2,482; Beijing 2004, 2,031)
topic("kulturo-komunumoj", "B2", "Du grandaj komunumoj: Brazilo kaj Ĉinio", """
Esperanto ne havas propran landon, sed en kelkaj landoj ĝi havas apartan historion. Du ekzemploj, malproksimaj unu de la alia, estas Brazilo kaj Ĉinio.

En Brazilo la lingvo forte ligiĝis kun la spiritisma movado. La Brazila Spiritisma Federacio, fondita en 1884, malfermis senpagan kurson de Esperanto jam en 1912, kaj en 1936 ĝi starigis propran Esperanto-fakon. En 1946 ĝi eldonis en Esperanto La libron de la spiritoj de Allan Kardec, la bazan verkon de la spiritismo. Multaj brazilaj spiritistoj vidis en Esperanto rimedon por venki la lingvajn barojn inter la popoloj. Brazilo dufoje gastigis la Universalan Kongreson: en 1981 en la ĉefurbo Brazilio, kun 1749 partoprenantoj, kaj en 2002 en Fortalezo, kun 1484.

En Ĉinio Esperanto havas same longan tradicion. Ekde 1950 aperas la revuo El Popola Ĉinio. Ĝis 2000 ĝi estis ĉiumonata papera gazeto; hodiaŭ ĝi estas retejo kun artikoloj kaj filmetoj, kaj ĝia redakcio eldonas ankaŭ librojn en Esperanto. Pekino dufoje gastigis la Universalan Kongreson: en 1986, kun 2482 partoprenantoj, kaj en 2004, kun 2031.

La du ekzemploj montras, ke Esperanto ne disvastiĝas egale. Ĝi kreskas tie, kie ĝi trovas grundon: movadon, kiu kunportas ĝin, aŭ instituciojn, kiuj subtenas ĝin dum jardekoj.
""", ["movado", "brazilo", "ĉinio"], "Brazilo kaj Ĉinio", [
    ("mc", "Kun kiu movado Esperanto forte ligiĝis en Brazilo?", [
        "Kun la spiritisma movado", "Kun la laborista movado", "Kun la skolta movado", "Kun la ekologia movado"]),
    ("mc", "Kion la Brazila Spiritisma Federacio eldonis en Esperanto en 1946?", [
        "La libron de la spiritoj de Allan Kardec", "La Fundamenton de Esperanto",
        "Brazilan Esperanto-vortaron", "La revuon El Popola Ĉinio"]),
    ("mc", "Kio ŝanĝiĝis ĉe El Popola Ĉinio post 2000?", [
        "Ĝi ne plu aperas kiel papera gazeto, sed kiel retejo", "Ĝi ĉesis aperi tute",
        "Ĝi komencis aperi ĉiusemajne", "Ĝi translokiĝis al Brazilo"]),
    ("mc", "Kiu kongreso en ĉi tiuj du landoj havis la plej multajn partoprenantojn?", [
        "Pekino 1986", "Brazilio 1981", "Fortalezo 2002", "Pekino 2004"]),
    ("fi", "Multaj spiritistoj vidis en Esperanto rimedon por venki la lingvajn ___ inter la popoloj.", "barojn", "vorto el la teksto; objekto, pluralo"),
    ("fi", "Brazilo ___ gastigis la Universalan Kongreson: en 1981 kaj en 2002. (du-)", "dufoje", "du + foj- + -e"),
    ("fi", "Ĝis 2000 El Popola Ĉinio estis ___ papera gazeto: ĝi aperis unufoje en monato. (monat-)", "ĉiumonata", "ĉiu- + monat- + -a"),
    ("fi", "Esperanto kreskas tie, kie ĝi trovas ___: movadon aŭ instituciojn, kiuj subtenas ĝin.", "grundon", "vorto el la teksto; objekto"),
    ("mc", "Kion la lasta alineo diras pri la disvastiĝo de Esperanto?", [
        "Ke ĝi kreskas precipe tie, kie movado aŭ institucioj subtenas ĝin longtempe",
        "Ke ĝi disvastiĝas egale en ĉiuj landoj", "Ke ĝi kreskas nur en grandaj landoj",
        "Ke ĝi bezonas oficialan statuson por kreski"]),
])

# ---------------------------------------------------------------- online
# https://en.wikipedia.org/wiki/Esperanto_Wikipedia (11 May 2001; Chuck Smith,
#   American; about 390,000 articles on 28 Nov 2026; the largest Wikipedia in
#   a constructed language)
# https://en.wikipedia.org/wiki/Lernu! (launched 21 Dec 2002; run by E@I;
#   free; 320,000 registered users in October 2018)
# https://bulteno.esperanto-usa.org/a/2015/03/40-duolingo/ (Duolingo beta
#   open to everyone since the end of May 2015, for English speakers only);
#   https://www.harvardmagazine.com/2015/12/encouraging-esperanto (more than
#   205,000 users by December 2015); courses through Spanish, Portuguese and
#   French exist later (change.org petition, no dates: none given here)
topic("kulturo-reto", "B1", "Esperanto en la reto", """
Hodiaŭ multaj homoj eklernas Esperanton ne en kurso, sed ĉe sia komputilo aŭ per sia telefono. La interreto donis al la lingvo novan vivon.

La 11-an de majo 2001 komenciĝis la Vikipedio en Esperanto. Ĝin fondis la usonano Chuck Smith. En 2026 ĝi havas ĉirkaŭ 390 000 artikolojn, kaj ĝi estas la plej granda Vikipedio en planlingvo. Ĉiu povas legi kaj korekti ĝin, kaj por multaj lernantoj ĝi estas la unua loko, kie ili legas veran tekston en Esperanto.

La 21-an de decembro 2002 aperis la retejo lernu!. Ĝin kreis kaj prizorgas E@I, grupo de junaj esperantistoj. La retejo estas senpaga, kaj ĝi proponas kursojn, vortaron kaj forumon. En 2018 ĝi havis 320 000 registritajn uzantojn.

Fine de majo 2015 aperis kurso de Esperanto ankaŭ ĉe Duolingo, la populara aplikaĵo por lingvolernado; unue nur por anglalingvanoj. Ĝis decembro de la sama jaro ĝin provis pli ol 205 000 homoj. Poste aperis kursoj ankaŭ por parolantoj de aliaj lingvoj.

Ĉu tio sufiĉas por vere ekparoli? Aplikaĵo povas instrui vortojn kaj gramatikon, sed paroli oni lernas parolante. Tial multaj retaj lernantoj poste serĉas homojn: en retaj babilejoj, en lokaj grupoj aŭ en renkontiĝoj.
""", ["interreto"], "Esperanto en la reto", [
    ("mc", "Kiam komenciĝis la Vikipedio en Esperanto?", ["En 2001", "En 1987", "En 2015", "En 1995"]),
    ("mc", "Kio estas speciala ĉe la Vikipedio en Esperanto?", [
        "Ĝi estas la plej granda Vikipedio en planlingvo", "Ĝi estas la plej granda Vikipedio entute",
        "Nur membroj de UEA rajtas korekti ĝin", "Ĝi estas la plej malnova Vikipedio"]),
    ("mc", "Kiu kreis kaj prizorgas la retejon lernu!?", [
        "E@I, grupo de junaj esperantistoj", "Duolingo", "La Akademio de Esperanto", "Chuck Smith sola"]),
    ("mc", "Por kiuj estis la unua Esperanto-kurso ĉe Duolingo?", [
        "Por anglalingvanoj", "Por hispanlingvanoj", "Por infanoj", "Por instruistoj de Esperanto"]),
    ("fi", "La retejo lernu! estas ___: oni ne devas pagi por ĝi.", "senpaga", "vorto el la teksto; a-vorto"),
    ("fi", "La ___ de la Vikipedio en Esperanto estas la usonano Chuck Smith.", "fondinto", "fond- + -int- + -o: tiu, kiu fondis"),
    ("fi", "Paroli oni lernas ___. (parol-)", "parolante", "aktiva participo, nuno; e-vorto"),
    ("fi", "En 2018 lernu! havis 320 000 ___ uzantojn. (registr-)", "registritajn", "pasiva participo, pasinteco; pluralo kun -n"),
])

# ---------------------------------------------------------------- native speakers
# https://en.wikipedia.org/wiki/Native_Esperanto_speakers (about 350 attested
#   families in 1996 and perhaps 1,000 families with some 2,000 children in
#   2004, both Corsetti; families with a shared native language or only
#   Esperanto in common; REF yearly since 1979; Daniel Bovet, 1957 Nobel
#   laureate; Petr Ginz, his drawing of Earth seen from the Moon aboard
#   Columbia, a Holocaust victim; George Soros on lists, disputed by Humphrey
#   Tonkin)
# https://en.wikipedia.org/wiki/Esperanto (infobox: c. 1,000 native speakers,
#   2022)
topic("kulturo-denaskuloj", "B2", "Denaskuloj", """
Esperanto estas planlingvo, sed ĝi ne plu estas nur lingvo, kiun oni lernas kiel plenkreskulo. Ekzistas homoj, kiuj parolas ĝin de la naskiĝo: la denaskuloj, aŭ denaskaj esperantistoj.

Kiel tio okazas? En kelkaj familioj la gepatroj havas malsamajn denaskajn lingvojn, kaj Esperanto estas ilia sola komuna lingvo; ĝi do nature fariĝas la lingvo de la hejmo. En aliaj familioj ambaŭ gepatroj havas la saman denaskan lingvon, sed konscie elektas paroli ankaŭ Esperanton kun siaj infanoj. Preskaŭ ĉiam la infanoj kreskas plurlingvaj: ili lernas samtempe la lingvon de la lando, kie ili loĝas.

Kiom da denaskuloj ekzistas, neniu scias precize. En 1996 Renato Corsetti povis montri ĉirkaŭ 350 familiojn, kaj en 2004 oni taksis, ke estas ĉirkaŭ mil familioj kun eble du mil infanoj. Aliaj taksoj parolas pri proksimume mil denaskuloj. La nombro estas malgranda, sed por lingvistoj tiuj familioj estas tre interesaj: ili montras, kiel infanoj ŝanĝas lingvon, kiun ili ricevis de plenkreskuloj.

Ekde 1979 tiaj familioj renkontiĝas ĉiujare dum la Renkontiĝo de Esperanto-Familioj. Inter la konataj denaskuloj estas Daniel Bovet, kiu en 1957 ricevis la Nobel-premion, kaj Petr Ginz, juna ĉeĥa verkisto kaj desegnisto, viktimo de la holokaŭsto; lia desegnaĵo de la Tero vidata de la Luno flugis en la kosmon kun la kosmopramo Columbia. Oni ofte mencias ankaŭ George Soros, sed tio estas pridubata.
""", ["denaskuloj"], "Denaskuloj", [
    ("mc", "Kiu estas denaskulo laŭ la teksto?", [
        "Homo, kiu parolas Esperanton de la naskiĝo", "Homo, kiu lernis Esperanton en la lernejo",
        "Homo, kiu naskiĝis en la jaro 1887", "Homo, kiu instruas Esperanton al infanoj"]),
    ("mc", "Kial en iuj familioj Esperanto nature fariĝas la lingvo de la hejmo?", [
        "Ĉar ĝi estas la sola komuna lingvo de la gepatroj", "Ĉar la lernejo postulas tion",
        "Ĉar la infanoj ne povas lerni aliajn lingvojn", "Ĉar UEA pagas al la familioj"]),
    ("mc", "Kion diras la teksto pri la nombro de denaskuloj?", [
        "Ke neniu scias ĝin precize, sed la taksoj estas inter mil kaj du mil",
        "Ke ekzistas precize 350 denaskuloj", "Ke ekzistas pli ol unu miliono",
        "Ke la lasta denaskulo mortis en 2004"]),
    ("mc", "Kion la teksto diras pri George Soros?", [
        "Ke oni ofte mencias lin kiel denaskulon, sed tio estas pridubata",
        "Ke li ricevis la Nobel-premion en 1957", "Ke li fondis la Renkontiĝon de Esperanto-Familioj",
        "Ke lia desegnaĵo flugis en la kosmon"]),
    ("fi", "Preskaŭ ĉiam la infanoj kreskas ___: ili parolas plurajn lingvojn.", "plurlingvaj", "vorto el la teksto; a-vorto, pluralo"),
    ("fi", "En 2004 oni ___, ke estas ĉirkaŭ mil familioj. (taks-)", "taksis", "pasinteco"),
    ("fi", "Ekde 1979 tiaj familioj ___ ĉiujare. (renkont-)", "renkontiĝas", "renkont- + -iĝ-; nuno"),
    ("fi", "Lia desegnaĵo flugis en la kosmon kun la ___ Columbia.", "kosmopramo", "vorto el la teksto"),
    ("mc", "Kial la denaskaj familioj interesas lingvistojn laŭ la teksto?", [
        "Ĉar ili montras, kiel infanoj ŝanĝas lingvon, kiun ili ricevis de plenkreskuloj",
        "Ĉar la infanoj parolas pli bonan Esperanton ol iu ajn alia",
        "Ĉar ili estas la solaj, kiuj parolas Esperanton hejme", "Ĉar ili ne lernas aliajn lingvojn"]),
])

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "90-kulturo.json"), "w", encoding="utf-8") as fh:
    json.dump(items, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
by = {}
for it in items:
    k = it.get("series_parent") or it["slug"]
    by[k] = by.get(k, 0) + 1
for k, v in by.items():
    print(f"  {k}: 1 reading + {v - 1} exercises")
print("90-kulturo.json", len(items))
