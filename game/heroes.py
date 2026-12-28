"""The hero: one look per title. Every look stands on its last row; each letter is a color."""

WIDTH, HEIGHT = 32, 38

LOOKS = (
    # Nameless
    ([
        "...............aa...............", "..............abca..............", "............aabdecaa............", "...........abbddeebca...........",
        "..........abddddeeeeca..........", "..........abdddffeeeca..........", ".........abdddffffeeeca.........", "........abddffffffffeeca........",
        "........abdgffffffffgeca........", "........abddhgffffgheeca........", "........abdffhffffhffeca........", ".......abddffffffffffeecaa......",
        ".......abdddiiiiiiiieeecaja.....", ".......abdddkkkkkkkkeeecalja....", ".......aabdddiiiiiieeecaaljja...", "......aababddddffeeeecacaljja...",
        ".....aabddabddddeeeecaeealjja...", "....aabddddaaaabcaaaaeeealjja...", "....abaaabdddddaaeeeeecaaljja...", "....abdddaabddddeeeecaaealjja...",
        "...abddddamaaaabcaaaanaealjja...", "...abdddcamooopaannnnnabaljja...", "...abdddcamoooopppnnnnabaljja...", "...abdddcaamoooonnpnnaabaljja...",
        "...abddcaqppppppppppppraaljja...", "...abddcaaamoooonnnnnaaaaaaaaa..", "...abddcaaamoooonnnnnaasssssssa.", "....aaacaamooooonnnnnnasssasssa.",
        "....atqaaamooooonnnnnnaaaauaaa..", "....atqavwaaaaamnaaaaaxxaaua....", "...atqqavwwwwxaaaavxxxxxaauaa...", "...atqqavwwwwxaqravxxxxxaauaa...",
        "..atqraavwwwxaqqrravxxxxaaarra..", "..araa.avwwwxaatraavxxxxa.aara..", "...a...avwwwxa.aa.avxxxxa...a...", "......avwwwwxa....avxxxxxa......",
        "......avwwwwxa....avxxxxxa......", ".....avwwwwwxa....avxxxxxxa.....",
    ], {
        "a": "#0E1030", "b": "#8C8398", "c": "#A89A9A", "d": "#5D566E", "e": "#403B52", "f": "#05050F", "g": "#D8CDB8", "h": "#FFFFFF",
        "i": "#B7AA98", "j": "#5C628C", "k": "#8E8272", "l": "#D5DBF5", "m": "#7A6A5C", "n": "#3B322E", "o": "#554840", "p": "#A89478",
        "q": "#474056", "r": "#332E42", "s": "#6B4B34", "t": "#6E6578", "u": "#8A5230", "v": "#5A5262", "w": "#3E384A", "x": "#2B2736",
    }),
    # Shadowborn
    ([
        "...............aa...............", "..............abca..............", "............aabdecaa............", "...........abbddeebca...........",
        "..........abddddeeeeca..........", "..........abdddffeeeca..........", ".........abdddffffeeeca.........", "........abddffffffffeeca........",
        "........abdgffffffffgeca........", "........abddhgffffgheeca........", "........abdffhffffhffeca........", ".......abddffffffffffeeca.......",
        ".......abdddffffffffeeeca.......", ".......abdddffffffffeeeca.......", "......aiabdddffffffeeecaja......", "....aaikkabddddffeeeecajjjaa....",
        "...aiikkkkabddddeeeecajjjjija...", "....aaikkkkaaaabcaaaajjjjjaa....", "....abaikkjaaikaajjaaijjjaca....", "...aabdaajallaikjjammajaaecaa...",
        "..anaddddaolllaijammmmaeeeeana..", "..anadddcaollllaammmmmabeeeana..", ".ahpnaddcaollcclmccmmmabeeahnna.", ".ahpnaddcaaoclllmmmcmaabeeahnna.",
        "ahppqnacaeacllllmmmmcarabahqnnna", "ahppnqqcaaaollllmmmmmaaabqqhnnna", "ahppnadcaaaollllmmmmmaaabeahnnna", "ahpnaaacaaolllllmmmmmmaacaaahnna",
        "hppnaeeaaaolllllmmmmmmaaarrahnnn", "hnaaeeeastaaaaaomaaaaauuarrraahn", "naveeeeasttttuaaaasuuuuuarrrrran", "aaveeeeasttttuaerasuuuuuarrrrraa",
        ".aveeeeastttuaeerrasuuuuarrrrra.", "aveeeeeastttuaeerrasuuuuarrrrrra", "aveeeerastttuaeerrasuuuuavrrrrra", "vraaveasttttuaverrasuuuuuarraavr",
        "ra.avrasttttuaavraasuuuuuavra.ar", "a...aastttttua.aa.asuuuuuuaa...a",
    ], {
        "a": "#0E1030", "b": "#5B5490", "c": "#A56BE0", "d": "#2C2852", "e": "#1C1938", "f": "#05050F", "g": "#B45AF2", "h": "#FFFFFF",
        "i": "#8A55C8", "j": "#3E2368", "k": "#5E3796", "l": "#25214A", "m": "#191634", "n": "#7A5BC0", "o": "#4A4478", "p": "#BFA8F0",
        "q": "#FFC94D", "r": "#131128", "s": "#3E3868", "t": "#211E42", "u": "#15132C", "v": "#3A3468",
    }),
    # Night Hunter
    ([
        "......abaa............aaba......", "......accbaa........aaccba......", ".......acdcba..aa..accbba.......", ".......acddaaaacbaaaabbba.......",
        ".......acdaccccdbcccbabba.......", "........acacddddbbbbbaba........", ".........acddddbbbbbbba.........", ".........acadddbbbbbaba.........",
        "........acdaadddbbbaabba........", ".........acaecadbaceaba.........", ".........acaaeadbaeaaba.........", "....aaaaaaacddadbabbbaaaaaaa....",
        "...affffffgacdddbbbbahffffffa...", "..afhgggghggacddbbbaiiiihiiifa..", "..agggghggggacadbabaiihiiiihia..", ".afgghgggghgacdaabbahiiiihiiifa.",
        "afghgggghgggacddbbbaiiihiiiihifa", ".aaagghgggghacadbabaihiiiihiaaa.", "...ahgggghgggaacbaahiiiihiiia...", "..afggghgggghggaahiiiihiiiihfa..",
        "..agaaaggghaggghiiiiaiiiiaaaia..", "...ajkkahgaaghgaaihiaaihallla...", "...ajkkagamnagaopaiappaiallla...", "...aaaaaaaamnnooppappaaaaaaaa...",
        "..ajjjjjaqamoonoppppparajjjjja..", "..ajjjjjaaamooonnppppaaajjjjja..", "..ajjjjjaaamoooopnpppaaajjjjja..", "..saaaaaaamoooooppnnppaaaaaaas..",
        "..tutqtaaamoooooppppnpaaatrtrt..", ".stststavwaaaaampaaaaaxxatststs.", ".stststavwwwwxaaaavxxxxxatststs.", ".susqsqavwwwwxaqravxxxxxarsrsrs.",
        ".auqqqqavwwwxaqqrravxxxxarrrrra.", "auqqqqqavwwwxaqqrravxxxxarrrrrra", "auqqqqravwwwxaqqrravxxxxaurrrrra", "uraauqavwwwwxauqrravxxxxxarraaur",
        "ra.auravwwwwxaauraavxxxxxaura.ar", "a...aavwwwwwxa.aa.avxxxxxxaa...a",
    ], {
        "a": "#0E1030", "b": "#A09A88", "c": "#FFFFFF", "d": "#D8D3C0", "e": "#5DFFB0", "f": "#8FA3A8", "g": "#4B626A", "h": "#22343C",
        "i": "#34474F", "j": "#7A5F4A", "k": "#4E3B30", "l": "#352722", "m": "#5A4A40", "n": "#C8A070", "o": "#3A2E2A", "p": "#28201E",
        "q": "#20363C", "r": "#15252A", "s": "#F4F7FF", "t": "#8B93C4", "u": "#3E5A60", "v": "#46565C", "w": "#28363C", "x": "#1A252A",
    }),
    # Moonblade
    ([
        "....abaa................aaba..ac", "....addbaa............aaddba.adc", ".....adedbaaaa.aa.aaaaddbba.adfc", ".....adeeeddaaaghaaaddbbbba.adca",
        ".a....adeeeagggijgghabbbba.adfca", "aha...adeeagiiiijjjjhabbba.adfca", "agha...aaaagiiiijjjjhaaaa.adffca", ".aghaa...agiiiiijjjjjha...adffca",
        ".agigha..aaiiiiijjjjjaa..addffca", ".agiiihaaagkdiiijjjdkhaaaaddfca.", "..agiiighagaakkaakkaahagadfdfca.", "..agiiiiiagiiaaaaaajjhajadfdfca.",
        "aagiiiiiiiagaiiaajjahajadffdfcaa", "ggiiiiiiiiagiaiaajajhajadffdfcah", "agiiiiiiiiiagiiaajjhajjadffdfcaa", ".agiiiiiiiiiaagaahaajjjadffdfca.",
        "..agiiiiiiiihaaghaagjjjadffdfca.", "...agiiiiihaaiiaajjaagjadffdfca.", "....aaaaahaiiihijhjjjahadfdfffca", "....agiiiagiiihijhjjjhadffdfffca",
        "...agiiiiagiihiijjhjjhadffdaaaal", "...agiiihagihiiijjjhjhaaaaalllll", "...agiiihagiihiijjhjjallllllllll", "...agiiihaagiihijhjjhalllllllaaa",
        "...agiihamagiihijhjjhaallllaaca.", "...agiihaaagiiihhjjjhaalaaaffca.", "..aagiihaaagiiiijjjjhaaadfdffca.", "..anaaahaagiiiiijjjjjhaadfdffca.",
        "..anmmmaaagiiiiijjjjjhaadfdfca..", "..anmmmaopaaaaaghaaaaaqqadffca..", ".anmmmmaoppppqaaaaoqqqqqadffcaa.", ".anmmmmaoppppqamraoqqqqqadfcara.",
        ".anmmmmaopppqammrraoqqqqadfcara.", "anmmmmmaopppqammrraoqqqqaacarrra", "anmmmmraopppqammrraoqqqqaacarrra", "nraanmaoppppqanmrraoqqqqqaaraanr",
        "ra.anraoppppqaanraaoqqqqqanra.ar", "a...aaopppppqa.aa.aoqqqqqqaa...a",
    ], {
        "a": "#0E1030", "b": "#8FA8E0", "c": "#3E7AC0", "d": "#FFFFFF", "e": "#C9DBFF", "f": "#6FB8E8", "g": "#E6EEFF", "h": "#8FE6FF",
        "i": "#7F8BC0", "j": "#4C5690", "k": "#7FE3FF", "l": "#FFC94D", "m": "#22397A", "n": "#3E63B0", "o": "#A9B6E0", "p": "#59649C",
        "q": "#363F70", "r": "#162654",
    }),
    # Void Reaper
    ([
        "...........aaabbbbbbbbbaaaaaaaac", "........aaabbbcccccccccbbbbbaccc", ".......abbbcccccccccccccccccaccc", "......abcccdddddddddddccccccaccc",
        ".....abccddaaaaaaaaaaadddddcaccc", ".....acddaaefffgghhhiaaaaaadaccc", "....addaaaefffgggghhhia...aaaaac", "...adaa.aejfgggggggghjia..aka..a",
        "....a...aefjggggggggjhia..ala...", "........aeffmjggggjmhhia..ala...", "........aefggmggggmgghia..ala...", ".......aeffgggggggggghhia.ala...",
        ".......aefffgggggggghhhia.ala...", ".......aefffgggggggghhhia.ala...", ".......aaefffgggggghhhiaa.ala...", "......anoaeffffgghhhhiappaaka...",
        "....aanoooaeffffhhhhiappppaka...", "...aqqaaanoaaaaeiaaaappaaaaka...", "..aqrrrranoooooaappppppassakaa..", "..aqrrranopaanoopppaanppasakaa..",
        ".aqrrrrapaatfanoppahtaapasakaia.", ".aqrrrrraiatffanpahhtaqassakaia.", "aqrrrrrrriatfufaahuhtaqssvvkasia", "aqrrrrrrriaffuffhhuhhaqsssavasia",
        "aqrrrrrriatffuffhhuhhtaqsvvkvsia", ".aqrrrrriatffuffhhuhhtaqssavaia.", ".aqriaaqiatffuffhhuhhtaqiaakaia.", ".aqvavfaiatffuffhhuhhtaiahakaia.",
        ".aiavevfaftffuffhhuhhthahhakaia.", "..avaeffftfffuffhhuhhhthhhakaa..", "...aefffftfffuffhhuhhhthhhaka...", "...aefffftfffuffhhuhhhthhhaka...",
        "...aefffffffffffhhhhhhhhhhaka...", "..aeffffffffffffhhhhhhhhhhakaa..", "..aeffffiaaeffffhhhhiaaehhakaa..", "..aeiaaeiaaefiaeiaehiaaeiaakaa..",
        ".aeia.aia..aiaaeiaaia..aiaakaia.", ".aia...a...aia.aa.aia...a.akaia.",
    ], {
        "a": "#0E1030", "b": "#C9B8FF", "c": "#8A6CE0", "d": "#FFFFFF", "e": "#6A4FC0", "f": "#2A2052", "g": "#05050F", "h": "#191334",
        "i": "#A184E8", "j": "#FF7A2C", "k": "#8A5230", "l": "#C98A55", "m": "#FFE59A", "n": "#FF8A5A", "o": "#D8402F", "p": "#8E1F2E",
        "q": "#7D62D8", "r": "#35286A", "s": "#211844", "t": "#4A3890", "u": "#110C26", "v": "#F3EEDC",
    }),
    # Sunslayer
    ([
        ".........aba..abba..aba.....c...", ".........adbaabddbaabda....cc...", "..a....aaeeeaeeeeeeaeeeaa.ceca..", ".ada..affeeeeeeeeeeeeeeffceecda.",
        ".agda..affeeaaaaaaaaeeffaceecda.", ".aghda..affagggggggdaffa.ceecda.", "..agda..afaghhhhiiiidafa.cejec..", "..aghda..aaghhhhiiiidaa..cejec..",
        "aaaghhda.agehhhhiiiieda.acejeeca", "ggghhhhdaagaehhhiiieadaacekjeeec", "aghhhhhhdagaajehiejaadaceekjeeca", "aghhehhhhaghhhahiaiiidceeekjeeca",
        ".aghhehhhhaghdhhiididaceeekjeca.", ".aghhhehhhaghhdhidiidaiceekjeca.", "..aghhhehhhaghhhiiidaiiceekjec..", "..aghhhhehhhaghddidaiiiecekjeec.",
        "...aaghhhhhhdaghidagiiiicekjeec.", "....aaghhhdaahagdaiaagiicekjeeec", "....agaadaahhhdaadiiiaaceekjeeec", "...aaghdaaghhdhkkidiidaceekjeeec",
        "...aghhdhaghhdkhikdiidceeekjeec.", "...aghdhdaghhhdhidiiidaceekjeec.", "..aaghdhdaghhhdhidiiidaceekjeec.", "..aaghdhdaaghdhhiididaagcekjeec.",
        "..aaghhdadagdhhhiiiddadacekjec..", "..aaghhdaaadhhhhiiiidaaaaaaaaaaa", ".adaghhdaaaghhhhiiiidaahhhhhhhhh", ".allaaadaaghhhhhiiiiidahhhaaahhh",
        ".alllllaaaghhhhhiiiiidaaaagggaaa", "allllllaghdaaaagdaaaadidaagggala", "allllllaghdhhdaaaagiididaagggala", "allllllaghhdhdallagidiidaagggala",
        "llaalllaghhddalaalagdiidaagggall", "la..allaghdhdaa..aagididalaaa.al", "a...allaghdhda....agididalla...a", "....alaghdhhda....agiididala....",
        ".....aaghhhhda....agiiiidaa.....", ".....aghhhhhda....agiiiiida.....",
    ], {
        "a": "#0E1030", "b": "#D8402F", "c": "#FF6A2C", "d": "#FF7A2C", "e": "#FFC94D", "f": "#FFF6CF", "g": "#C9562F", "h": "#3A1A20",
        "i": "#241018", "j": "#FFFFFF", "k": "#FFF0B0", "l": "#B8302A",
    }),
    # Eclipse Monarch
    ([
        "...aba....a..aacdaa..a....aba...", "...aeba..adaaccfdcdaada..aeba...", "..aeggba.acdacffdddacda.aebbba..", "..aegggbaacfcffhhddcddaaebbbba..",
        "...aegggeacffffhhdddddaebbbba...", "a...aegggacfffffddddddabbbba...a", "haaaaegggacfffffddddddabbbbaaaah", "aiihaaeggaaaaaaaaaaaaaabbbaaiiha",
        ".affiiaaaaajkkkklllljaaaaaamafa.", ".aikffkkhaiajnkkllnjahailaopmaa.", "..aikkffkaiaaajaajaaahalfaopma..", ".aikkkkkfaikkkkaallllhafaopppma.",
        "aikkkkkkkfaikakaalalhaflaopmpmaa", "ikkkkkkkkkaikakaalalhalaoppmppma", "aaikkkkkkkkaikkaallhallaoppmppma", "..aikkkkkkkkaaiklhaalllaoppmppma",
        "..aikkkkkkkkhaaihaailllaoppmppma", ".aikkkkkkkhaakqaaqlaailaoppmppma", ".aikkkkkhaakfkqqqqlflaaaoppmppma", "ahaaaaaaaaikfqqqqqqflhaaaopmpmaa",
        ".aaaikkkkaikkfqqqqfllhalaopmpma.", "..aaikkkhaikkfqqqqfllaaiaopmpmaa", "..aaikkkhaikkfkqqlfladaiaopmpmad", ".aqaikkkhaaikkfklfllhadaaaaaaaad",
        ".aqaikkharaikkfklfllhacccccccccd", ".aqaikkhaaaikkkfflllhacddddddddd", "aqraikkhaaaikkkkllllhacdddaaaddd", "aqrraaahaaikkkkklllllhaaaarrraaa",
        "aqrrrrraaaikkkkklllllhaaaarrrasa", "aqrrrrraikaaaaaihaaaaalhaarrrasa", "aqrrrrraiffkkhaaaaillffhaarrrasa", "aqrrrrraikkffharsaiffllhaarrrasa",
        "aqrrrrraikkkharrssailllhaarrrasa", "qrrrrrraikkkharrssailllhaaaaaass", "qrrrrrraikkkharrssailllhaaccdass", "qrrrrraikkkkharrssaillllhaadasss",
        "qsaaaqaikkkkhaaaaaaillllhaadaaqs", "sa...aikkkkkha....ailllllhaa..as",
    ], {
        "a": "#0E1030", "b": "#8E7050", "c": "#FFF1B8", "d": "#A8641F", "e": "#FFF6DF", "f": "#F5BC45", "g": "#D8C09A", "h": "#F2413C",
        "i": "#8C84C8", "j": "#FF3A3A", "k": "#2C2748", "l": "#1B1830", "m": "#FF5A4A", "n": "#FFE59A", "o": "#FFFFFF", "p": "#3A1420",
        "q": "#E8303A", "r": "#9E1A30", "s": "#5E1024",
    }),
    # Zero Light
    ([
        "...aa......................aa...", "..ba........................ab..", "..ba........................ab..", "..baa..........aa..........aab..",
        "..bbaaa.......baab.......aaabb..", "...bbaaaaaccccbaabccccaaaaabb...", "a...bbbaacccdcbaabcdcccaabbb...a", "ba...bccdccdcccbbcccdccdccb...ab",
        ".baa.eeccdccccccccccccdccee.aab.", "..bbcefeeccccdcddcdcccceefecbb..", "aabbaefffeeccddddddcceefffeabbaa", ".bbbaeegfffeeddddddeefffgeeabbb.",
        "...bbceeeeeeddddddddeeeeeecbb...", ".aabcccccccddeeddeeddcccccccbaa.", "..bbcccccccddedhhdeddcccccccbb..", ".....ccccddddddhhddddddcccc.....",
        ".....ceiiihiiiiiigiiihiiiec.....", ".....ceieeiieieeegieiieeiec.....", "......ceieeeieeggfgieeeiec......", "......ceeeeeeeeggggeeeeeec......",
        "......ccieegeegffgeegeeicc......", ".......ciieeggffifggeeiic.......", ".......ccieeggffffggeeicc.......", ".......dciieegffffgeeiic........",
        "......ddccieegffffgeeiccd.......", "......dddciiegfiifgeiicdd.......", ".....dddccciieffffeiiccddd......", ".....dd.cccciiiiiiiicchhdd.a....",
        "......d.ccccccccccccchhhd.ccj...", ".......dcccccjjjbbbhhhhd...c....", ".......dcccccbbbdddhhhhd...cc...", ".......icicccjjjbbbhhhihi.cc....",
        "........cccccbbbdddhhhhh..cc....", "........cccccjjjbbbhhhhh.ccc....", "........cccccc..cchhhhhhcccc....", "........ccccc....cchhhhhccc.....",
        "..................cccccc........", "........i.i.i......i.i.i........",
    ], {"a": "#A5A3B2", "b": "#4B4957", "c": "#2A2832", "d": "#403E4C", "e": "#050409", "f": "#CF8CFF", "g": "#7F2BD9", "h": "#191820", "i": "#ECEAF4", "j": "#767483"}),
)


def portrait(rows, width, height, top=0):
    """The head and shoulders, for the small windows."""
    left = (WIDTH - width) // 2
    return [row[left:left + width] for row in rows[top:top + height]]


def face(c, look, x, y, width, height, top=0):
    """Paints the portrait into a window. The dragon's head is too big for the usual double size."""
    rows, colors = look
    if look is LOOKS[-1]:
        c.sprite(rows[:height], x + (width - WIDTH) // 2, y, colors)
    else:
        c.sprite(portrait(rows, width // 2, height // 2, top), x, y, colors, 2)
