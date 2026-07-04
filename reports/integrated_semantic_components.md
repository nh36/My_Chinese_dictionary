# Integrated semantic components

- Current semantic source: `main.tex`
- Earlier pilot semantic source: `key references/My_Chinese_dictionary/main.tex`
- Normalization config: `data/semantic_components/semantic_aliases.json`
- Integrated items: 328
- Items present in both sources: 194
- Current-only items: 35
- Pilot-only items: 0
- Entry-form aliases matched to canonical semantic rows: 0
- Blocked ambiguous aliases configured: 4
- Blocked ambiguous aliases used in entries: 0
- Needs-review labels used in entries: 0
- Placeholder labels used in entries: 0
- Duplicate abbreviations with multiple graphs: 2
- Duplicate graphs with true conflicts: 0
- Intentional scoped duplicate graphs: 1
- Ambiguous abbreviations used in entries: 0
- Abbreviations used in entries but missing from the semantic list: 0

## Blocked ambiguous aliases

| Alias | Candidate canonical labels | Reason |
| --- | --- | --- |
| `bos` | `bos`, `grunn` | Blocked as an inferred alias because bos is canonical for 牛, but also appears parenthetically in 犛 grunn(iens). |
| `den` | `dent`, `molar` | Blocked because it can refer to dent/tooth material or surface from molar/dens explanations. |
| `dens` | `dent`, `molar` | Blocked because it can refer to dent/tooth material or surface from molar/dens explanations. |
| `os` | `or`, `oss` | Blocked because it can refer to 口/or or 骨/oss. |

## Duplicate abbreviations across different graphs

| Abbreviation | Graphs |
| --- | --- |
| `discr` | `一`; `旁` |
| `prior` | `坴`; `𦰩` |

## Intentional scoped duplicate graphs

| Graph | Abbreviation | Scope | Only in | Note |
| --- | --- | --- | --- | --- |
| `田` | `forn` | only_in | 盧 | Same visible graph as 田/ager, but different semantic label and restricted use. |

## Integrated inventory

| Graph | Abbr. | Expanded Latin | Notes | Usage policy | Scope | Only in | Duplicate graph | Note | Entry-form aliases | Used in dictionary | Provenance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `辛` | `acr` | `acr(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `黹` | `acu` | `acu(laria)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `尚` | `adhuc` | `adhuc` | (shàng) - / (still, yet, even, still more) | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `曰` | `ait` | `ait` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `永` | `aetern` | `aetern(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `田` | `ager` | `ager` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `白` | `alb` | `alb(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `韋` | `alut` | `alut(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `高` | `alt` | `alt(us)` |  | require_live_usage | general |  |  |  |  | no | current_main_tex, earlier_pilot |
| `辵` | `amb` | `amb(ulo)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `黽` | `amph` | `amph(ibium)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `古` | `antiqu` | `antiqu(us)` | (gǔ) - / (ancient, old) | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `弓` | `arc` | `arc(us)` | (gōng) - / (bow) | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `水` | `aq` | `aq(ua)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `耒` | `aratr` | `aratr(um)` | (lěi) - / (plow) | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `木` | `arb` | `arb(or)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `耳` | `aur` | `aur(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `鳥` | `av` | `av(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `竹` | `bamb` | `bamb(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `須` | `barb` | `barb(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `\symbol{"268DE}` | `barbil` | `barbil(ia)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `豸` | `best` | `best(ia)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `廾` | `biman` | `biman(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `牛` | `bos` | `bos` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `尸` | `cadaver` | `cadaver` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `缶` | `cad` | `cad(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `履` | `calce` | `calce(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `兀` | `calv` | `calv(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `犬` | `can` | `can(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `首` | `cap` | `cap(ut)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `匚` | `caps` | `caps(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `肉` | `carn` | `carn(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `厂` | `caut` | `caut(es)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `穴` | `cav` | `cav(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `鹿` | `cerv` | `cerv(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `釆` | `cern` | `cern(ere)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `止` | `cess` | `cess(o)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `申` | `tend` | `tend(o)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, current_main_tex, earlier_pilot, earlier_pilot |
| `單` | `cicad` | `cicad(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `雚` | `ciconia` | `ciconia` | (in 飌) | require_live_usage | only_in | 飌 |  |  |  | yes | current_main_tex, earlier_pilot |
| `丹` | `cinnabar` | `cinnabar(is)` | (in 彤) | require_live_usage | only_in | 彤 |  |  |  | yes | current_main_tex, earlier_pilot |
| `囗` | `cla` | `cla(usum)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `尢` | `claud` | `claud(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `囟` | `fontan` | `fontan(ella)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `思` | `cogit` | `cogit(o)` | (sī) - / (to think, to ponder) | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `丘/丠` | `coll` | `coll(is)` |  | require_live_usage | general |  |  |  |  | no | current_main_tex, earlier_pilot |
| `貝` | `conch` | `conch(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `心` | `cor` | `cor` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `𤼽` | `coron` | `coron(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `革` | `cori` | `cori(um)` | (gé) - / (leather, to reform, to revolutionize) | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `角` | `corn` | `corn(u)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `身` | `corp` | `corp(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `尾` | `caud` | `caud(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `髟` | `crin` | `crin(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `刀` | `cult` | `cult(er)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `走` | `curr` | `curr(o)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `鬼` | `daemon` | `daemon` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `欠` | `dehab` | `dehab(eo)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `去` | `depart` | `depart(ire)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `齒` | `dent` | `(dens), dent(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `又` | `dextr` | `dextr(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `言` | `dic` | `dic(o)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `一` | `discr` | `discr(imen)` | (only in 丕) | require_live_usage | only_in | 丕 |  |  |  | yes | current_main_tex |
| `旁` | `discr` | `discr(imen)` | (only in 旁) | require_live_usage | only_in | 旁 |  |  |  | yes | current_main_tex |
| `音` | `son` | `son(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, current_main_tex, earlier_pilot, earlier_pilot |
| `寸` | `digit` | `digit(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `舍` | `dom` | `dom(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `龍` | `dracon` | `(draco), dracon(is)` | (in 龏) | require_live_usage | only_in | 龏 |  |  |  | no | current_main_tex, earlier_pilot |
| `甘` | `dulc` | `dulc(is)` | (in 甞) | require_live_usage | only_in | 甞 |  |  |  | yes | current_main_tex, earlier_pilot |
| `八` | `dvid` | `dvid(o)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `食` | `ed` | `ed(o)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `行` | `eo` | `eo` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `象` | `elephant` | `elephant(us)` | (xiàng) - | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `馬` | `equ` | `equ(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `出` | `ex` | `ex(ire)` |  | require_live_usage | general |  |  |  |  | no | current_main_tex, earlier_pilot |
| `工` | `fabr` | `fabr(ica)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `頁` | `fac` | `fac(ies)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `庚` | `flagell` | `flagell(um)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `女` | `fem` | `fem(ina)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `攴` | `fer` | `fer(io)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `勹` | `flect` | `flect(o)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `子` | `fili` | `fili(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `臤` | `firm` | `firm(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `炎` | `flamm` | `flamm(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `川` | `fluvi` | `fluvi(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `𣒚` | `foll` | `foll(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `嗇` | `frug` | `frug(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `田` | `forn` | `forn(us)` | (only in 盧) | require_live_usage | only_in | 盧 | intentional_scoped_duplicate | Same visible graph as 田/ager, but different semantic label and restricted use. |  | no | current_main_tex, earlier_pilot |
| `\symbol{"2201C}` | `fov` | `fov(ere)` | (only in 筑) | require_live_usage | only_in | 筑 |  |  |  | yes | current_main_tex, earlier_pilot |
| `黃` | `galb` | `galb(inus)` | (only in 黈?) | require_live_usage | only_in | 黈? |  |  |  | no | current_main_tex, earlier_pilot |
| `仌` | `glac` | `glac(ies)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `玉` | `gem` | `gem(ma)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `屮` | `germ` | `germ(en)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `癶` | `grad` | `grad(us)` |  | require_live_usage | general |  |  |  |  | no | current_main_tex, earlier_pilot |
| `禾` | `gran` | `gran(um)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `㐭` | `granar` | `granar(ium)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `犛` | `grunn` | `(bos) grunn(iens)` | (only in 斄) | require_live_usage | only_in | 斄 |  |  |  | no | current_main_tex, earlier_pilot |
| `旨` | `gust` | `gust(us)` | (in 嘗) | require_live_usage | only_in | 嘗 |  |  |  | yes | current_main_tex, earlier_pilot |
| `戈` | `hallebard` | `hallebard(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `殳` | `hast` | `hast(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `艸` | `herb` | `herb(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `人` | `hom` | `hom(o)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `矛` | `iacul` | `iacul(um)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `火` | `ign` | `ign(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `疒` | `infirm` | `infirm(itas)` | (recovered from entry usage) | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `入` | `intro` | `intro` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `己` | `ipse` | `ipse` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `兮` | `io` | `io` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `誩` | `iurg` | `iurg(ium)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `敕` | `iuss` | `iuss(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `石` | `lap` | `lap(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `匸` | `latebr` | `latebr(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `广` | `lax` | `lax(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `斤` | `libra` | `libra` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `系` | `lig` | `lig(amen)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `舌` | `lingu` | `lingu(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `巾` | `lint` | `lint(eum)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `月` | `luna` | `luna` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `光` | `lux` | `lux` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `大` | `magn` | `magn(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `歹` | `mal` | `mal(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `手` | `man` | `man(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `男` | `masc` | `masc(ulus)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `巫` | `mag` | `mag(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `午` | `meridi` | `meridi(es)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `金` | `met` | `met(allum)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `黍` | `mil` | `mil(ium)` | (only in 黎?) | require_live_usage | only_in | 黎? |  |  |  | yes | current_main_tex, earlier_pilot |
| `臣` | `ministr` | `ministr(er)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `牙` | `molar` | `molar(is dens)` |  | require_live_usage | general |  |  |  |  | no | current_main_tex, earlier_pilot |
| `山` | `mon` | `mon(s)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `死` | `mort` | `mort(uus)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `鼠` | `rod` | `rod(entia)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `䖵` | `insect` | `insect(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `鼻` | `nas` | `nas(um)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `网` | `nass` | `nass(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `隶` | `nex` | `nex(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `非` | `ne` | `ne` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `舟` | `nav` | `nav(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `黑` | `niger` | `niger` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `雲` | `nimb` | `nimb(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `旡` | `non` | `non` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `監` | `observ` | `observ(o)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `舛` | `obs` | `obs(isto)` |  | require_live_usage | general |  |  |  |  | no | current_main_tex, earlier_pilot |
| `目` | `ocul` | `ocul(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `鬲` | `olla` | `olla` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `米` | `oryz` | `oryz(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `口` | `or` | `(os,) or(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `骨` | `oss` | `(os,) oss(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `戶` | `ost` | `ost(ium)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `羊` | `ov` | `ov(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `帛` | `pann` | `pann(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `宮` | `palat` | `palat(ium)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `幺` | `parv` | `parv(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `亠` | `pav` | `pav(ilio)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `步` | `pass` | `pass(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `隹` | `passer` | `passer` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `足` | `ped` | `(pes,) ped(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `皮` | `pell` | `pell(is)` | (in 皽) | require_live_usage | only_in | 皽 |  |  |  | yes | current_main_tex, earlier_pilot |
| `毛` | `pil` | `pil(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `冃` | `pile` | `pile(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `聿` | `pincern` | `pincern(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `魚` | `pis` | `pis(cis)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `民` | `pleb` | `pleb(s)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `羽` | `plum` | `plum(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `雨` | `pluv` | `pluv(ia)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `豕` | `porc` | `porc(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `韭` | `porr` | `porr(um)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `門` | `port` | `port(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `殺` | `occid` | `occid(o)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `可` | `poss` | `poss(um)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `玄` | `profund` | `profund(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `卜` | `prognosc` | `prognosc(ere)` | (in 鼑) | require_live_usage | only_in | 鼑 |  |  |  | yes | current_main_tex, earlier_pilot |
| `坴` | `prior` | `prior(phonogramma)` | (only in 燅) | require_live_usage | only_in | 燅 |  |  |  | yes | current_main_tex |
| `𦰩` | `prior` | `prior(phonogramma)` | (only in 艱) | require_live_usage | only_in | 艱 |  |  |  | yes | current_main_tex |
| `廴` | `progred` | `progred(ior)` | (in 廷) | require_live_usage | only_in | 廷 |  |  |  | yes | current_main_tex, earlier_pilot |
| `鬥` | `pugn` | `pugn(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `方` | `quadr` | `quadr(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `支` | `ram` | `ram(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `反` | `revers` | `revers(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `赤` | `ruf` | `ruf(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `屵` | `rup` | `rup(es)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `矢` | `sagit` | `sagit(ta)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `鹵` | `sal` | `sal(is)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `㯻` | `sac` | `sac(cus)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `血` | `sangu` | `sangu(is)` | \item 章 sculp(ō) (in 贛) | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `戊` | `secur` | `secur(is)` | (in 戚) | require_live_usage | only_in | 戚 |  |  |  | yes | current_main_tex, earlier_pilot |
| `片` | `segm` | `segm(entum)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `老` | `sen` | `sen(ex)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `糸` | `ser` | `ser(icum)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `虫` | `serp` | `serp(ens)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `林` | `silv` | `silv(a)` | (lín) - / (forest) | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `日` | `sol` | `sol` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `卩` | `sign` | `sign(o)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `㝱` | `somn` | `somn(ium)` | (méi) - | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `晶` | `splend` | `splend(or)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `示` | `spirit` | `spirit(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `立` | `sto` | `sto` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `鼓` | `tabur` | `tabur` | (only in 鼛?) | require_live_usage | only_in | 鼛? |  |  |  | yes | current_main_tex, earlier_pilot |
| `宀` | `tect` | `tect(um)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `瓦` | `teg` | `teg(ula)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `亯` | `templ` | `templ(um)` | (in 䈞) | require_live_usage | only_in | 䈞 |  |  |  | no | current_main_tex, earlier_pilot |
| `丮` | `ten` | `ten(eo)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `土` | `terr` | `terr(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `龠` | `tibia` | `tibia` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `虍` | `tigr` | `tigr(is)` | (hū) - / (tiger) | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `鼎` | `trip` | `trip(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `斗` | `trull` | `trull(a)` | (dǒu) - / (dipper, ladle) | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `乑` | `turb` | `turb(a)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `爾` | `tu` | `tu` | (you, your) | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `阜` | `tum` | `tum(ulus)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `壴` | `tympan` | `tympan(um)` | (zhù) - | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `邑` | `urb` | `urb(s)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `熊` | `urs` | `urs(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `箕` | `vann` | `vann(us)` |  | require_live_usage | general |  |  |  |  | no | current_main_tex, earlier_pilot |
| `气` | `vapor` | `vapor` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `皿` | `vas` | `vas(um)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `車` | `vehic` | `vehic(ulum)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `來` | `veni` | `veni(ō)` |  | require_live_usage | general |  |  |  |  | no | current_main_tex, earlier_pilot |
| `胃` | `ventri` | `ventri(culus)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `風` | `vent` | `vent(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `衣` | `vest` | `vest(imentum)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `夂` | `vestig` | `vestig(ium)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `㫃` | `vex` | `vex(illum)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `里` | `vic` | `vic(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `見` | `vid` | `vid(eo)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `酉` | `vin` | `vin(um)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `士` | `vir` | `vir` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `力` | `virt` | `virt(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex, earlier_pilot |
| `面` | `vult` | `vult(us)` |  | require_live_usage | general |  |  |  |  | yes | current_main_tex |
| `㗊` | `clam` | `clam(or)` |  | require_live_usage | general |  |  | Many mouths; outcry or shout. |  | yes | semantic_label_supplement |
| `㢟` | `extens` | `extens(us)` |  | require_live_usage | general |  |  | Old form of 延; extend/travel far. |  | yes | semantic_label_supplement |
| `㱃` | `bib` | `bib(it)` |  | require_live_usage | general |  |  | To drink. |  | yes | semantic_label_supplement |
| `丂` | `halit` | `halit(us)` |  | require_live_usage | general |  |  | Breath/exhalation. |  | yes | semantic_label_supplement |
| `丌` | `pedest` | `pedest(al)` |  | require_live_usage | general |  |  | Pedestal. |  | yes | semantic_label_supplement |
| `丵` | `caesp` | `caesp(es)` |  | require_live_usage | general |  |  | Tufted grass; clustered growth. |  | yes | semantic_label_supplement |
| `凡` | `lanx` | `lanx` |  | require_live_usage | general |  |  | Tray or flat dish. |  | yes | semantic_label_supplement |
| `䀠` | `binoc` | `binoc(ulus)` |  | require_live_usage | general |  |  | Two eyes. |  | yes | semantic_label_supplement |
| `䇂` | `falx` | `falx` |  | require_live_usage | general |  |  | Sickle. |  | yes | semantic_label_supplement |
| `厶` | `priv` | `priv(atus)` |  | require_live_usage | general |  |  | Private/self. |  | yes | semantic_label_supplement |
| `匕` | `cyath` | `cyath(us)` |  | require_live_usage | general |  |  | Spoon or ladle. |  | yes | semantic_label_supplement |
| `兔` | `lepus` | `lepus` |  | require_live_usage | general |  |  | Rabbit/hare. |  | yes | semantic_label_supplement |
| `二` | `duo` | `duo` |  | require_live_usage | general |  |  | Two equal lines. |  | yes | semantic_label_supplement |
| `十` | `iung` | `iung(o)` |  | require_live_usage | general |  |  | Knotted-cord / joining form. |  | yes | semantic_label_supplement |
| `𠨍` | `coram` | `coram` |  | require_live_usage | general |  |  | Two people facing each other. |  | yes | semantic_label_supplement |
| `𠩺` | `fiss` | `fiss(ura)` |  | require_live_usage | general |  |  | To split or rive. |  | yes | semantic_label_supplement |
| `𭚧` | `emiss` | `emiss(io)` |  | require_live_usage | general |  |  | Bow-firing / discharge / launch. |  | yes | semantic_label_supplement |
| `覀` | `velam` | `velam(en)` |  | require_live_usage | general |  |  | Cover/veil. |  | yes | semantic_label_supplement |
| `豈` | `perc` | `perc(ussio)` |  | require_live_usage | general |  |  | Drum / percussion. |  | yes | semantic_label_supplement |
| `告` | `nunt` | `nunt(io)` |  | require_live_usage | general |  |  | To tell, announce. |  | yes | semantic_label_supplement |
| `囧` | `fenestr` | `fenestr(a)` |  | require_live_usage | general |  |  | Window-like form. |  | yes | semantic_label_supplement |
| `壺` | `urn` | `urn(a)` |  | require_live_usage | general |  |  | Urn or pot. |  | yes | semantic_label_supplement |
| `几` | `sell` | `sell(a)` |  | require_live_usage | general |  |  | Small stool. |  | yes | semantic_label_supplement |
| `勻` | `aequ` | `aequ(us)` |  | require_live_usage | general |  |  | Equal / even / balanced. |  | yes | semantic_label_supplement |
| `北` | `dors` | `dors(um)` |  | require_live_usage | general |  |  | Back; back-to-back. |  | yes | semantic_label_supplement |
| `卪` | `nod` | `nod(us)` |  | require_live_usage | general |  |  | Joint or node. |  | yes | semantic_label_supplement |
| `危` | `peril` | `peril(um)` |  | require_live_usage | general |  |  | Danger; peril. |  | yes | semantic_label_supplement |
| `冖` | `velum` | `velum` |  | require_live_usage | general |  |  | Covering or canopy. |  | yes | semantic_label_supplement |
| `向` | `echo` | `echo` |  | require_live_usage | general |  |  | Echo / resonance. |  | yes | semantic_label_supplement |
| `文` | `script` | `script(um)` |  | require_live_usage | general |  |  | Patterned / written / tattooed form. |  | yes | semantic_label_supplement |
| `彣` | `vari` | `vari(us)` |  | require_live_usage | general |  |  | Variegated / literary. |  | yes | semantic_label_supplement |
| `昱` | `luc` | `luc(em)` |  | require_live_usage | general |  |  | Bright / shining. |  | yes | semantic_label_supplement |
| `旦` | `auror` | `auror(a)` |  | require_live_usage | general |  |  | Sunrise / dawn. |  | yes | semantic_label_supplement |
| `夕` | `nox` | `nox` |  | require_live_usage | general |  |  | Night / evening. |  | yes | semantic_label_supplement |
| `朩` | `lign` | `lign(um)` |  | require_live_usage | general |  |  | Wood / timber. |  | yes | semantic_label_supplement |
| `谷` | `vall` | `vall(is)` |  | require_live_usage | general |  |  | Valley. |  | yes | semantic_label_supplement |
| `皀` | `cib` | `cib(us)` |  | require_live_usage | general |  |  | Bowl of rice / food. |  | yes | semantic_label_supplement |
| `香` | `fragr` | `fragr(ans)` |  | require_live_usage | general |  |  | Fragrant / sweet-smelling. |  | yes | semantic_label_supplement |
| `正` | `rect` | `rect(us)` |  | require_live_usage | general |  |  | Straight / correct. |  | yes | semantic_label_supplement |
| `比` | `comp` | `comp(ar)` |  | require_live_usage | general |  |  | Compare / juxtapose. |  | yes | semantic_label_supplement |
| `瓜` | `cucur` | `cucur(bita)` |  | require_live_usage | general |  |  | Gourd. |  | yes | semantic_label_supplement |
| `柬` | `leg` | `leg(o)` |  | require_live_usage | general |  |  | Select / choose. |  | yes | semantic_label_supplement |
| `殸` | `cymb` | `cymb(alum)` |  | require_live_usage | general |  |  | Stone chime / percussion instrument. |  | yes | semantic_label_supplement |
| `爿` | `lect` | `lect(us)` |  | require_live_usage | general |  |  | Bed / bedboard. |  | yes | semantic_label_supplement |
| `異` | `divers` | `divers(us)` |  | require_live_usage | general |  |  | Different / unusual. |  | yes | semantic_label_supplement |
| `盾` | `scut` | `scut(um)` |  | require_live_usage | general |  |  | Shield. |  | yes | semantic_label_supplement |
| `習` | `exerc` | `exerc(itium)` |  | require_live_usage | general |  |  | Practice / learn. |  | yes | semantic_label_supplement |
| `舁` | `elev` | `elev(are)` |  | require_live_usage | general |  |  | Raise / carry. |  | yes | semantic_label_supplement |
| `色` | `color` | `color` |  | require_live_usage | general |  |  | Color / complexion. |  | yes | semantic_label_supplement |
| `生` | `nasc` | `nasc(i)` |  | require_live_usage | general |  |  | Life / birth / sprouting. |  | yes | semantic_label_supplement |
| `臼` | `mortar` | `mortar(ium)` |  | require_live_usage | general |  |  | Mortar. |  | yes | semantic_label_supplement |
| `閃` | `fulg` | `fulg(or)` |  | require_live_usage | general |  |  | Flash / sparkle. |  | yes | semantic_label_supplement |
| `華` | `flor` | `flor` |  | require_live_usage | general |  |  | Flower / blossoming brilliance. |  | yes | semantic_label_supplement |
| `雈` | `strix` | `strix` |  | require_live_usage | general |  |  | Owl. |  | yes | semantic_label_supplement |
| `麥` | `trit` | `trit(icum)` |  | require_live_usage | general |  |  | Wheat. |  | yes | semantic_label_supplement |
| `麻` | `cann` | `cann(abis)` |  | require_live_usage | general |  |  | Hemp. |  | yes | semantic_label_supplement |
| `㕣` | `palud` | `palud(is)` |  | require_live_usage | general |  |  | Marsh or wetland between mountains. |  | yes | semantic_label_supplement |
| `㣇` | `fasc` | `fasc(is)` |  | require_live_usage | general |  |  | Bundle / gathered mass. |  | yes | semantic_label_supplement |
| `丷` | `furc` | `furc(a)` |  | require_live_usage | general |  |  | Forked, split-open upper form. |  | yes | semantic_label_supplement |
| `丿` | `obliq` | `obliq(uus)` |  | prospective | general |  |  | Left-falling oblique stroke. |  | no | semantic_label_supplement |
| `乚` | `unc` | `unc(us)` |  | prospective | general |  |  | Hooked terminal stroke. |  | no | semantic_label_supplement |
| `乙` | `uncin` | `uncin(us)` |  | require_live_usage | general |  |  | Hooked / curving terminal graph. |  | yes | semantic_label_supplement |
| `倠` | `avis` | `avis` |  | require_live_usage | general |  |  | Bird-like component in 雁. |  | yes | semantic_label_supplement |
| `儿` | `crur` | `crur(a)` |  | require_live_usage | general |  |  | Leg-like human base / knees. |  | yes | semantic_label_supplement |
| `共` | `commun` | `commun(is)` |  | require_live_usage | general |  |  | Together / common / held-up object with two hands. |  | yes | semantic_label_supplement |
| `卂` | `celer` | `celer(is)` |  | require_live_usage | general |  |  | Swift / flying component in 迅. |  | yes | semantic_label_supplement |
| `吅` | `bivoc` | `bivoc(is)` |  | require_live_usage | general |  |  | Two mouths / outcry. |  | yes | semantic_label_supplement |
| `呂` | `spina` | `spina` |  | require_live_usage | general |  |  | Spine / vertebral pair. |  | yes | semantic_label_supplement |
| `喦` | `sax` | `sax(um)` |  | require_live_usage | general |  |  | Rocky / craggy mass. |  | yes | semantic_label_supplement |
| `夸` | `glor` | `glor(ia)` |  | require_live_usage | general |  |  | Boast / magnified form. |  | yes | semantic_label_supplement |
| `委` | `genuf` | `genuf(lectere)` |  | require_live_usage | general |  |  | Kneeling woman / bent posture. |  | yes | semantic_label_supplement |
| `室` | `cella` | `cella` |  | require_live_usage | general |  |  | Room / chamber / house. |  | yes | semantic_label_supplement |
| `尋` | `brach` | `brach(ium)` |  | require_live_usage | general |  |  | Armspan / measure. |  | yes | semantic_label_supplement |
| `尺` | `regul` | `regul(a)` |  | require_live_usage | general |  |  | Ruler / measuring rod. |  | yes | semantic_label_supplement |
| `巜` | `riv` | `riv(us)` |  | require_live_usage | general |  |  | Stream / channel. |  | yes | semantic_label_supplement |
| `弋` | `clav` | `clav(us)` |  | require_live_usage | general |  |  | Peg / sharp stake. |  | yes | semantic_label_supplement |
| `引` | `tract` | `tract(us)` |  | require_live_usage | general |  |  | Draw / pull. |  | yes | semantic_label_supplement |
| `恣` | `cupi` | `cupi(dus)` |  | require_live_usage | general |  |  | Desire / indulge oneself. |  | yes | semantic_label_supplement |
| `是` | `ver` | `ver(us)` |  | require_live_usage | general |  |  | Right / true / correct. |  | yes | semantic_label_supplement |
| `桀` | `hero` | `heros` |  | require_live_usage | general |  |  | Outstanding hero / valiant figure. |  | yes | semantic_label_supplement |
| `皃` | `spec` | `spec(ies)` |  | require_live_usage | general |  |  | Appearance / visage. |  | yes | semantic_label_supplement |
| `縣` | `susp` | `susp(ensus)` |  | require_live_usage | general |  |  | Hang / suspend. |  | yes | semantic_label_supplement |
| `臥` | `procumb` | `procumb(ere)` |  | require_live_usage | general |  |  | Lie down / recline. |  | yes | semantic_label_supplement |
| `至` | `adven` | `adven(ire)` |  | require_live_usage | general |  |  | Arrive / reach. |  | yes | semantic_label_supplement |
| `蜀` | `bombyx` | `bombyx` |  | require_live_usage | general |  |  | Silkworm / insect graph. |  | yes | semantic_label_supplement |
| `豐` | `abund` | `abund(ans)` |  | require_live_usage | general |  |  | Abundance / fullness. |  | yes | semantic_label_supplement |
| `重` | `grav` | `grav(is)` |  | require_live_usage | general |  |  | Heavy / weight. |  | yes | semantic_label_supplement |
| `镸` | `long` | `long(us)` |  | require_live_usage | general |  |  | Long / extended form. |  | yes | semantic_label_supplement |
| `龴` | `curv` | `curv(us)` |  | prospective | general |  |  | Curved top / hooked upper element. |  | no | semantic_label_supplement |
| `𠂇` | `laev` | `laev(us)` |  | require_live_usage | general |  |  | Left-hand / left-side element. |  | yes | semantic_label_supplement |
| `𠌵` | `anser` | `anser` |  | require_live_usage | general |  |  | Goose / bird component in 鴈. |  | yes | semantic_label_supplement |
| `𠚕` | `odont` | `odont(us)` |  | require_live_usage | general |  |  | Tooth row / dental graph. |  | yes | semantic_label_supplement |
| `𠬜` | `preh` | `preh(endere)` |  | require_live_usage | general |  |  | Grasp / seize / entangle. |  | yes | semantic_label_supplement |
| `𠬪` | `carp` | `carp(ere)` |  | require_live_usage | general |  |  | Pluck / pick by hand. |  | yes | semantic_label_supplement |
| `𬅟` | `desid` | `desid(erium)` |  | require_live_usage | general |  |  | Desire / wishing heart. |  | yes | semantic_label_supplement |
| `㚣` | `mulier` | `mulier(es)` |  | require_live_usage | general |  |  | Women / female cluster. |  | yes | semantic_label_supplement |
| `丶` | `punct` | `punct(um)` |  | prospective | general |  |  | Dot / point / marked dot. |  | no | semantic_label_supplement |
| `叹` | `suspir` | `suspir(are)` |  | require_live_usage | general |  |  | Sigh / exclaiming mouth. |  | yes | semantic_label_supplement |
| `吂` | `vict` | `vict(or)` |  | require_live_usage | general |  |  | Victory / winning-abundance family. |  | yes | semantic_label_supplement |
