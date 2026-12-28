"""What the hero can do: three skills and an ultimate for every title. No two titles share an attack."""
# attack and name; the fourth is the ultimate
BOOK = (
    (("wave", "Rusty Arc"), ("boulder", "Rolling Stone"), ("bomb", "Lucky Bomb"), ("cuts", "Never Fall")),
    (("dash", "Shadow Step"), ("rain", "Dagger Rain"), ("hands", "Grasping Dark"), ("waltz", "Midnight Waltz")),
    (("claws", "Rending Claws"), ("arrow", "Heartseeker"), ("trap", "Iron Jaws"), ("hunt", "Wild Hunt")),
    (("boomerang", "Twin Crescents"), ("pillar", "Frost Garden"), ("shafts", "Moonbeam"), ("moon", "Moonfall")),
    (("chains", "Soul Chains"), ("vortex", "Hollow Maw"), ("souls", "Wailing Souls"), ("scythe", "Final Harvest")),
    (("serpent", "Ember Serpent"), ("tornado", "Burning Gale"), ("beam", "Solar Lance"), ("dawn", "Burning Dawn")),
    (("hammer", "Royal Verdict"), ("march", "King's March"), ("lightning", "Crimson Decree"), ("swords", "Crown of Ruin")),
    (("orbs", "Dead Stars"), ("shatter", "Broken Sky"), ("clock", "Zero Hour"), ("void", "Zero Light")),
)
ICONS = {
    "wave": [".....ww..", "...wwm...", "..wwm....", ".wwm.....", ".wwm.....", ".wwm.....", "..wwm....", "...wwm...", ".....ww.."],
    "boulder": ["...mmm...", ".mmwwmm..", ".mwwmmmd.", "mmwmmkmd.", "mmmmkkmd.", "mmkmmmdd.", ".mmmmmd..", "..mddd...", "ww.w.ww.w"],
    "bomb": ["......w.w", ".....m.w.", "....m.w.w", "..dddd...", ".dwwddd..", ".dwdddd..", ".dddddd..", "..dddd...", "........."],
    "cuts": ["w.......w", ".w.....w.", "..w...w..", "...w.w...", "....w....", "...m.m...", "..m...m..", ".m.....m.", "d.......d"],
    "dash": ["........w", "......ww.", "d...www..", ".d.wwm...", "..dwm.d..", "..wmd..d.", ".wm..d...", "wm....d..", "m........"],
    "rain": ["w...w...w", "m...m...m", "m.w.m.w.m", "..m...m..", "..m...m..", "w...w...w", "m...m...m", "m...m...m", "........."],
    "hands": ["w..w..w..", "m..m..m.w", "m..m..m.m", "mm.mm.m.m", ".mmmmmmmm", ".mmmmmmm.", "..mmmmm..", "..dmmmd..", "..ddddd.."],
    "waltz": ["....w....", ".w..w..w.", "..w...w..", ".........", "ww..m..ww", ".........", "..w...w..", ".w..w..w.", "....w...."],
    "claws": ["w...w...w", "w...w...w", "wm..wm..w", ".w...w..m", ".wm..wm..", "..w...w..", "..wm..wm.", "...w...w.", "....m...m"],
    "arrow": [".........", "...w.....", "..ww..m.m", ".www.m.m.", "wwwddddd.", ".www.m.m.", "..ww..m.m", "...w.....", "........."],
    "trap": ["w.......w", "mw.....wm", "m.w...w.m", "mw.....wm", "m.w...w.m", "mw.....wm", ".mw...wm.", "..mmmmm..", "ddddddddd"],
    "hunt": ["w.......w", "ww.....ww", "wwwwwwwww", "wkkwwwkkw", "wwkwwwkww", ".wwwwwww.", "..wwkww..", "..wmwmw..", "...m.m..."],
    "boomerang": ["..wwww...", ".wwmm....", "wwm......", "wm....d..", "wm...d.d.", "wwm....d.", ".wwmm.dd.", "..wwwww..", "........."],
    "pillar": ["....w....", "....w....", "...wm....", "...wm..w.", ".w.wm..w.", ".wmwmm.wm", ".wmwmmwmm", "wmmwmmwmm", "ddddddddd"],
    "shafts": ["mwwm.....", "mwwm.....", "mwwm..mwm", "mwwm..mwm", "mwwm..mwm", "mwwm..mwm", "mwwm..mwm", "mwwm..mwm", "dddd..ddd"],
    "moon": ["...www...", ".wwwwwww.", ".wwmwwww.", "wwwwwwmww", "wmwwwwwww", "wwwwmwwww", ".wwwwwww.", ".wwmwwww.", "...www..."],
    "chains": ["ww.......", "w.w......", ".wwm.....", "..m.m....", "...mww...", "....w.w..", ".....wwm.", "......m.m", ".......mm"],
    "vortex": ["..mmmm...", ".m....ww.", "m..dd...w", "m.dkkd..w", "m.dkkd..m", "w..dd...m", "w.......m", ".ww....m.", "...mmmm.."],
    "souls": ["..wwwww..", ".wwwwwww.", ".wkkwkkw.", ".wkkwkkw.", ".wwwkwww.", "..wwwww..", "..wkwkw..", "...d.d...", "..d.d...."],
    "scythe": ["..wwwww..", ".wwmmmwd.", "ww.....d.", "w......d.", ".......d.", "......d..", "......d..", "......d..", ".....d..."],
    "serpent": ["..www....", ".wkwww...", "wwwwww...", "....wmm..", "..mmmm...", ".mmm.....", ".mm...dd.", ".mmmmddd.", "..mmmd..."],
    "tornado": ["wwwwwwwww", ".mmmmmmm.", "..wwwwww.", "...mmmmm.", "..wwww...", "...mmm...", "...ww....", "....m....", "...d....."],
    "beam": [".........", "........d", "ddddddddm", "mmmmmmmmw", "wwwwwwwww", "mmmmmmmmw", "ddddddddm", "........d", "........."],
    "dawn": ["....w....", ".w..w..w.", "..w...w..", "...www...", ".wwwwwww.", ".wwwwwww.", "wwwwwwwww", "ddddddddd", ".d.d.d.d."],
    "hammer": [".wwwww...", ".mmmmm...", ".mmmmm...", ".mmmmmddd", ".mmmmmddd", ".mmmmm...", ".wwwww...", ".........", "ddddddddd"],
    "march": ["....w....", "...ww....", "..mmmmm..", ".mmmmmmm.", ".mkkmkkm.", ".mmmkmmm.", ".mmmkmmm.", "..mmkmm..", "...d.d..."],
    "lightning": [".....ww..", "....ww...", "...ww....", "..wwwww..", "....ww...", "...ww....", "..ww.....", ".ww......", ".w......."],
    "swords": ["....w....", "....w....", "....w....", "....w....", "....w....", "....m....", "..mmmmm..", "....d....", "....d...."],
    "orbs": ["...ww....", "..wmmd...", "..wmmd...", "...dd....", ".........", ".ww...ww.", "wmmd.wmmd", "wmmd.wmmd", ".dd...dd."],
    "shatter": ["w...w...w", ".w..w..m.", "..w.w.m..", "...wwm...", "wwwwwwmmm", "...mwm...", "..m.w.m..", ".m..m..d.", "m...m...d"],
    "clock": ["..mmmmm..", ".m..w..m.", "m...w...m", "m...w...m", "m...ww..m", "m.....w.m", "m.......m", ".m.....m.", "..mmmmm.."],
    "void": ["...mmm...", ".mm...mm.", ".m.kkk.m.", "m.kkkkk.m", "wwwwwwwww", "m.kkkkk.m", ".m.kkk.m.", ".mm...mm.", "...mmm..."],
}
KNIFE = [".d.", ".d.", "ddd", "wmd", "wmd", "wmd", "wmd", ".w.", ".w."]
SKULL = ["..wwwww....d", ".wwwwwwwm.d.", "wwkkwkkwmm..", "wwkkwkkwwmd.", "wwwwkwwwmm.d", ".wwwwwwwm.d.", ".wkwkwkw.d..", "..w.w.w....."]
DRAGON = ["..............dd....dd", ".............dmd...dmd", "............dmm..ddmd.", "..........dmmmdddmmd..", "....ddddmmmmmmmmmmd...", ".ddmmmmkkmmmmmmmmmmdd.", "dmwwmmmmkkkmmmmmmmmmmd",
          "dwkwwwwmmwkmmmmmmmmmdd", "dwwwwwwwwwwmmmmmmmmmd.", ".wkwkkwkkwkwmmmmmmmmdd", "..k.kkkkkkkkwwmmmmmmd.", ".....wkkwkkwwmmmmmmd..", "...dwwwwwwwwwmmmmmdd..", "....ddmmmmmmmmmmdd....", "......dddddddddd......"]
KNIGHT = ["....gg....", "...kddk...", "..kddddk..", "..kwwddk..", "..kddddk..", ".kkkddkkk.", "kmmmkdddkm", "kmgmkdddkm", "kmgmkddkmm", "kmmmkddkmm", ".kmkdddkm.", "..kkdddk.."]
STEPS = [".kdkkdk...", "kdk..kdk..", "kkk..kkk.."], ["..kddk....", "..kddk....", "..kkkk...."]

# small things that drift through the air while a title fights; one for every title
MOTES = (
    ["wm", "md"], [".mm.", "mwwm", "mwmd", ".md."], ["..mw", ".mmw", "dmm.", "d..."], ["..w..", "..m..", "wmwmw", "..m..", "..w.."],
    [".www..", "wwwww.", "wkwkw.", "wwwwwm", ".wwmmd", "..d.d."], [".w.", "wmw", "mdm", ".d."], ["w...", "mw..", ".mmw", "..md"], ["w", "w", "m", "m", "d"],
)
# what each title breaks: two light sides, two dark ones, the thickness, the glowing edge
ROCK = (
    ("#C9A98C", "#A37F66", "#7A5A4A", "#54392F", "#2E1D1A", "#FFF1D8"), ("#9A5AD0", "#7038A4", "#4C2478", "#331654", "#1C0A32", "#FFFFFF"),
    ("#7FA08A", "#557A66", "#3A5848", "#253C32", "#12221B", "#FFFFFF"), ("#FFFFFF", "#C8EEFF", "#8ACBF0", "#5A9AD0", "#2C5A94", "#FFFFFF"),
    ("#8A74D8", "#5C489E", "#40307A", "#2A1D58", "#150D33", "#FFE59A"), ("#FFC05A", "#E87A30", "#A83E20", "#5E2018", "#2A0C0C", "#FFF6CF"),
    ("#E05060", "#A8283A", "#701828", "#45101C", "#20060C", "#F5BC45"), ("#6A55C8", "#48379A", "#33266F", "#241A54", "#1C1248", "#FFFFFF"),
)
