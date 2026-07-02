# Baxter-Sagart series crosswalk (draft)

- This is a non-invasive analytic layer. GSC IDs remain the stable reference organization.
- All groups are draft proposals; no rendered entry movement is applied in this pass.
- Generated at: 2026-07-02T21:11:26.919378+00:00
- GSC series examined from curation packets: 1145

## Summary

- Proposed exact matches (`keep-as-schussler`): 893
- Proposed mergers (`merge-under-primary`): 20
- Proposed splits (`split-schussler-series`): 9
- Needs human review: 208
- Connected components across merger/split proposals: 26
- Overlap members in multiple proposal groups: 3
- Safe pilot candidates selected: 4

## Sources consulted for this draft

- Repository data: `data/entries/curation/*.json`, `data/entries/integrated_series/*.json`, `data/derived/bs_gsr.csv`.
- Hand-authored B&S note evidence from integrated notes (for explicit merge hints).
- Located wiki references (for review context, not auto-applied as migration rules):
  - https://en.wikiversity.org/wiki/Character_List_for_Karlgren%27s_GSR (retrieved 2026-07-02T21:11:26.919378+00:00)
  - https://en.wikiversity.org/wiki/Character_List_for_Schuessler%27s_CGSR (retrieved 2026-07-02T21:11:26.919378+00:00)
  - https://en.wikiversity.org/wiki/Character_List_for_Baxter%26Sagart (retrieved 2026-07-02T21:11:26.919378+00:00)
  - https://en.wikibooks.org/w/index.php?title=Character_List_for_Karlgren%27s_GSR&oldid=3229525 (retrieved 2026-07-02T21:11:26.919378+00:00)

- Wikiversity/Wikibooks assessment: The Wikiversity/Wikibooks crosswalk pages are primarily character lists with occasional short merger notes (often citing personal communication). They are useful for membership checks but usually do not provide full palaeographic argumentation.
- Local Baxter–Sagart 2014 copies found and consulted:
  - Baxter & Sagart 2014 English PDF: `Baxter & Sagart 2014 Old_Chinese_A_New_Reconstruction.pdf`
  - Baxter & Sagart 2014 Chinese translation PDF: `Baxter & Sagart 2014 上古汉语音系构拟（北大翻译版）.pdf`

## Connected-component handling for merger/split proposals

| component_id | all GSC IDs involved | source groups | actions represented | root conflicts | recommended handling |
| --- | --- | --- | --- | --- | --- |
| `cc-0001` | `03-12` | `draft-bs-split-03-12` | `split-schussler-series` | `-` | `split-review` |
| `cc-0002` | `04-26, 04-29` | `draft-bs-gsr-0961` | `merge-under-primary` | `-` | `safe-pilot-merge` |
| `cc-0003` | `04-38, 06-14` | `draft-bs-gsr-0945` | `merge-under-primary` | `04-38:ny, 06-14:liṅ` | `root-changing-review` |
| `cc-0004` | `05-03, 08-11, 08-22` | `draft-bs-gsr-1260` | `merge-under-primary` | `05-03:kyk, 08-11:tek, 08-22:mek` | `root-changing-review` |
| `cc-0005` | `05-37, 13-74` | `draft-bs-gsr-1062` | `merge-under-primary` | `-` | `safe-pilot-merge` |
| `cc-0006` | `07-16, 07-19` | `draft-bs-gsr-1238` | `merge-under-primary` | `07-16:te, 07-19:lay` | `root-changing-review` |
| `cc-0007` | `07-33, 18-03, 18-10, 18-17, 28-07` | `draft-bs-gsr-1240, draft-bs-note-0001` | `merge-under-primary` | `18-10:ray, 18-17:pay, 28-07:kuy` | `overlap-review` |
| `cc-0008` | `12-13` | `draft-bs-split-12-13` | `split-schussler-series` | `-` | `split-review` |
| `cc-0009` | `13-03, 16-08` | `draft-bs-gsr-1041, draft-bs-split-16-08` | `merge-under-primary, split-schussler-series` | `-` | `overlap-review` |
| `cc-0010` | `13-10, 16-02, 16-28, 16-29` | `draft-bs-gsr-1244` | `merge-under-primary` | `13-10:qu, 16-02:ku, 16-28:ku, 16-29:ku` | `root-changing-review` |
| `cc-0011` | `13-38` | `draft-bs-split-13-38` | `split-schussler-series` | `-` | `split-review` |
| `cc-0012` | `13-71, 16-36, 36-24` | `draft-bs-gsr-1154` | `merge-under-primary` | `-` | `note-only-for-now` |
| `cc-0013` | `15-07, 27-20` | `draft-bs-gsr-1009` | `merge-under-primary` | `-` | `safe-pilot-merge` |
| `cc-0014` | `16-22, 16-33` | `draft-bs-gsr-1149` | `merge-under-primary` | `-` | `note-only-for-now` |
| `cc-0015` | `16-27, 19-22` | `draft-bs-gsr-0013` | `merge-under-primary` | `-` | `note-only-for-now` |
| `cc-0016` | `22-05` | `draft-bs-split-22-05` | `split-schussler-series` | `-` | `split-review` |
| `cc-0017` | `23-11, 25-15` | `draft-bs-gsr-0256` | `merge-under-primary` | `23-11:kueṅ, 25-15:quan` | `root-changing-review` |
| `cc-0018` | `23-12, 25-13` | `draft-bs-gsr-0167` | `merge-under-primary` | `-` | `note-only-for-now` |
| `cc-0019` | `24-15` | `draft-bs-split-24-15` | `split-schussler-series` | `-` | `split-review` |
| `cc-0020` | `26-03, 26-05, 29-14` | `draft-bs-gsr-1241` | `merge-under-primary` | `26-03:kiy, 26-05:kiy, 29-14:nit` | `root-changing-review` |
| `cc-0021` | `26-16, 26-32` | `draft-bs-gsr-0595, draft-bs-split-26-16` | `merge-under-primary, split-schussler-series` | `-` | `overlap-review` |
| `cc-0022` | `26-18, 26-30` | `draft-bs-gsr-1237` | `merge-under-primary` | `26-18:ly, 26-30:tsit` | `root-changing-review` |
| `cc-0023` | `29-20, 29-33, 31-22` | `draft-bs-gsr-1257` | `merge-under-primary` | `29-20:qik, 29-33:qik, 31-22:mit` | `root-changing-review` |
| `cc-0024` | `29-30` | `draft-bs-split-29-30` | `split-schussler-series` | `-` | `split-review` |
| `cc-0025` | `30-19, 30-20` | `draft-bs-gsr-0503` | `merge-under-primary` | `-` | `safe-pilot-merge` |
| `cc-0026` | `36-02` | `draft-bs-split-36-02` | `split-schussler-series` | `-` | `split-review` |

## High-confidence exact matches

| B&S group | primary GSC | member GSC IDs | Schuessler heads | proposed Nathan root | action | confidence | recommended action | evidence types | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `draft-bs-gsr-0049` | `01-01` | `01-01` | `古` | `ka` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 古. |
| `draft-bs-gsr-0803` | `01-09` | `01-09` | `豦` | `ra` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 豦. |
| `draft-bs-gsr-0096` | `01-20` | `01-20` | `䀠` | `kuak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 䀠. |
| `draft-bs-gsr-0086` | `01-41` | `01-41` | `杵` | `qa` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 杵. |
| `draft-bs-gsr-0082` | `01-42` | `01-42` | `余` | `-` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 余. |
| `draft-bs-gsr-0063` | `01-46` | `01-46` | `兔` | `la` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 兔. |
| `draft-bs-gsr-0047` | `01-47` | `01-47` | `邪` | `qa` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 邪. |
| `draft-bs-gsr-0069` | `01-51` | `01-51` | `𧆨` | `ra` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 𧆨. |
| `draft-bs-gsr-0090` | `01-62` | `01-62` | `疋` | `-` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 疋. |
| `draft-bs-gsr-0766` | `02-01` | `02-01` | `各` | `kak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 各. |
| `draft-bs-gsr-0776` | `02-02` | `02-02` | `𧮫` | `ɡak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 𧮫. |
| `draft-bs-gsr-0785` | `02-03` | `02-03` | `𢧢` | `kak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 𢧢. |
| `draft-bs-gsr-0787` | `02-05` | `02-05` | `𡭴` | `kak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 𡭴. |
| `draft-bs-gsr-0774` | `02-06` | `02-06` | `郭` | `kuak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 郭. |
| `draft-bs-gsr-0784` | `02-08` | `02-08` | `蒦` | `quak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 蒦. |
| `draft-bs-gsr-0767` | `02-09` | `02-09` | `壑` | `qak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 壑. |
| `draft-bs-gsr-0779` | `02-10` | `02-10` | `赫` | `qak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 赫. |
| `draft-bs-gsr-0805` | `02-13` | `02-13` | `亞` | `ʔak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 亞. |
| `draft-bs-gsr-0788` | `02-14` | `02-14` | `屰` | `ṅak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 屰. |
| `draft-bs-gsr-0801` | `02-16` | `02-16` | `度` | `tak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 度. |
| `draft-bs-gsr-0795` | `02-17` | `02-17` | `石` | `tak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 石. |
| `draft-bs-gsr-0804` | `02-18` | `02-18` | `庶` | `tak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 庶. |
| `draft-bs-gsr-0791` | `02-19` | `02-19` | `炙` | `tak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 炙. |
| `draft-bs-gsr-0794` | `02-20` | `02-20` | `尺` | `tak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 尺. |
| `draft-bs-gsr-0780` | `02-22` | `02-22` | `乇` | `tak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 乇. |
| `draft-bs-gsr-0792` | `02-23` | `02-23` | `㡿` | `qak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 㡿. |
| `draft-bs-gsr-0793` | `02-24` | `02-24` | `赤` | `qak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 赤. |
| `draft-bs-gsr-0790` | `02-25` | `02-25` | `睪` | `lak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 睪. |
| `draft-bs-gsr-0807` | `02-26` | `02-26` | `射` | `lak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 射. |
| `draft-bs-gsr-0800` | `02-27` | `02-27` | `亦` | `qak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 亦. |
| `draft-bs-gsr-0796` | `02-28` | `02-28` | `夕` | `rak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 夕. |
| `draft-bs-gsr-0797` | `02-29` | `02-29` | `席` | `tak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 席. |
| `draft-bs-gsr-0806` | `02-31` | `02-31` | `乍` | `tsak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 乍. |
| `draft-bs-gsr-0798` | `02-32` | `02-32` | `昔` | `sak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 昔. |
| `draft-bs-gsr-0770` | `02-33` | `02-33` | `索` | `sak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 索. |
| `draft-bs-gsr-0769` | `02-34` | `02-34` | `朔` | `ṅak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 朔. |
| `draft-bs-gsr-0799` | `02-35` | `02-35` | `舄` | `qak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 舄. |
| `draft-bs-gsr-0781` | `02-37` | `02-37` | `百` | `pak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 百. |
| `draft-bs-gsr-0782` | `02-38` | `02-38` | `白` | `pak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 白. |
| `draft-bs-gsr-0772` | `02-39` | `02-39` | `霸` | `pak` | `keep-as-schussler` | `high` | `-` | `repo-data` | Current rendering keeps separate GSC entries. Member heads: 霸. |

_Showing first 40 of 879 rows._

## High-confidence mergers

| B&S group | primary GSC | member GSC IDs | Schuessler heads | proposed Nathan root | action | confidence | recommended action | evidence types | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `draft-bs-gsr-0961` | `04-26` | `04-26, 04-29` | `止, 止` | `ty` | `merge-under-primary` | `high` | `safe-pilot-merge` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, karlgren-gsr-subletter-alignment, oc-root-pattern, online-reference, palaeographic-literature, schuessler-rationale-recovered` | Current rendering keeps separate GSC entries. Member heads: 止, 止. |
| `draft-bs-gsr-0945` | `04-38` | `04-38, 06-14` | `乃, 孕` | `ny` | `merge-under-primary` | `high` | `root-changing-review` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, online-reference` | Current rendering keeps separate GSC entries. Member heads: 乃, 孕. |
| `draft-bs-gsr-1062` | `05-37` | `05-37, 13-74` | `冒, 冒` | `muk` | `merge-under-primary` | `high` | `safe-pilot-merge` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, karlgren-gsr-subletter-alignment, oc-root-pattern, online-reference, palaeographic-literature` | Current rendering keeps separate GSC entries. Member heads: 冒, 冒. |
| `draft-bs-gsr-1238` | `07-16` | `07-16, 07-19` | `豸, 豕` | `te` | `merge-under-primary` | `high` | `root-changing-review` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, online-reference` | Current rendering keeps separate GSC entries. Member heads: 豸, 豕. |
| `draft-bs-gsr-1240` | `07-33` | `07-33, 28-07` | `買, 乖` | `-` | `merge-under-primary` | `high` | `overlap-review` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, oc-root-pattern, online-reference` | Current rendering keeps separate GSC entries. Member heads: 買, 乖. |
| `draft-bs-note-0001` | `07-33` | `07-33, 18-03, 18-10, 18-17` | `買, ?, 羅, 罷` | `-` | `merge-under-primary` | `high` | `overlap-review` | `baxter-sagart-book, explicit-bs-note, online-reference, repo-internal-current-root, wikiversity-bs-note` | Explicit Baxter-Sagart merge note in hand-authored material. Roots currently attested in curation members: pay, ray. |
| `draft-bs-gsr-1041` | `13-03` | `13-03, 16-08` | `丂, 号` | `ku` | `merge-under-primary` | `high` | `overlap-review` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, oc-root-pattern, online-reference` | Current rendering keeps separate GSC entries. Member heads: 丂, 号. |
| `draft-bs-gsr-1244` | `13-10` | `13-10, 16-02, 16-28, 16-29` | `薅, 羔, 羔, 羔` | `qu` | `merge-under-primary` | `high` | `root-changing-review` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, online-reference` | Current rendering keeps separate GSC entries. Member heads: 薅, 羔, 羔, 羔. |
| `draft-bs-gsr-1154` | `13-71` | `13-71, 16-36, 36-24` | `髟, 髟, 髟` | `sam` | `merge-under-primary` | `high` | `note-only-for-now` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, oc-root-pattern, online-reference` | Current rendering keeps separate GSC entries. Member heads: 髟, 髟, 髟. |
| `draft-bs-gsr-1009` | `15-07` | `15-07, 27-20` | `蟲, 蟲` | `luṅ` | `merge-under-primary` | `high` | `safe-pilot-merge` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, karlgren-gsr-subletter-alignment, oc-root-pattern, online-reference, palaeographic-literature, variant-graph-layering` | Current rendering keeps separate GSC entries. Member heads: 蟲, 蟲. |
| `draft-bs-gsr-1149` | `16-22` | `16-22, 16-33` | `少, 小` | `sew` | `merge-under-primary` | `high` | `note-only-for-now` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, oc-root-pattern, online-reference` | Current rendering keeps separate GSC entries. Member heads: 少, 小. |
| `draft-bs-gsr-0013` | `16-27` | `16-27, 19-22` | `擾, 𧴪` | `miw` | `merge-under-primary` | `high` | `note-only-for-now` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, oc-root-pattern, online-reference` | Current rendering keeps separate GSC entries. Member heads: 擾, 𧴪. |
| `draft-bs-gsr-0256` | `23-11` | `23-11, 25-15` | `瞏, 袁` | `kueṅ` | `merge-under-primary` | `high` | `root-changing-review` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, online-reference` | Current rendering keeps separate GSC entries. Member heads: 瞏, 袁. |
| `draft-bs-gsr-0167` | `23-12` | `23-12, 25-13` | `奐, 奐` | `qon` | `merge-under-primary` | `high` | `note-only-for-now` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, oc-root-pattern, online-reference` | Current rendering keeps separate GSC entries. Member heads: 奐, 奐. |
| `draft-bs-gsr-1241` | `26-03` | `26-03, 26-05, 29-14` | `計, 計, 替` | `kiy` | `merge-under-primary` | `high` | `root-changing-review` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, online-reference` | Current rendering keeps separate GSC entries. Member heads: 計, 計, 替. |
| `draft-bs-gsr-0595` | `26-16` | `26-16, 26-32` | `屖, 屖` | `ly` | `merge-under-primary` | `high` | `overlap-review` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, oc-root-pattern, online-reference` | Current rendering keeps separate GSC entries. Member heads: 屖, 屖. |
| `draft-bs-gsr-1237` | `26-18` | `26-18, 26-30` | `彝, 自` | `ly` | `merge-under-primary` | `high` | `root-changing-review` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, online-reference` | Current rendering keeps separate GSC entries. Member heads: 彝, 自. |
| `draft-bs-gsr-1257` | `29-20` | `29-20, 29-33, 31-22` | `溢, 溢, 戌` | `qik` | `merge-under-primary` | `high` | `root-changing-review` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, online-reference` | Current rendering keeps separate GSC entries. Member heads: 溢, 溢, 戌. |
| `draft-bs-gsr-0503` | `30-19` | `30-19, 30-20` | `勿, 勿` | `mut` | `merge-under-primary` | `high` | `safe-pilot-merge` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, karlgren-gsr-subletter-alignment, oc-root-pattern, online-reference, palaeographic-literature` | Current rendering keeps separate GSC entries. Member heads: 勿, 勿. |

## Possible mergers needing review

| B&S group | primary GSC | member GSC IDs | Schuessler heads | proposed Nathan root | action | confidence | recommended action | evidence types | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `draft-bs-gsr-1260` | `05-03` | `05-03, 08-11, 08-22` | `覈, 隻, 簚` | `kyk` | `merge-under-primary` | `medium` | `root-changing-review` | `baxter-sagart-book, baxter-sagart-database, bs-gsr-base-cluster, online-reference` | Current rendering keeps separate GSC entries. Member heads: 覈, 隻, 簚. |

## Possible splits needing review

| B&S group | primary GSC | member GSC IDs | Schuessler heads | proposed Nathan root | action | confidence | recommended action | evidence types | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `draft-bs-split-03-12` | `03-12` | `03-12` | `庚` | `kaṅ` | `split-schussler-series` | `medium` | `split-review` | `baxter-sagart-book, manual-review-needed, online-reference` | Draft split candidate only; keep current rendering unchanged until reviewed. |
| `draft-bs-split-12-13` | `12-13` | `12-13` | `公` | `qoṅ` | `split-schussler-series` | `medium` | `split-review` | `baxter-sagart-book, manual-review-needed, online-reference` | Draft split candidate only; keep current rendering unchanged until reviewed. |
| `draft-bs-split-13-38` | `13-38` | `13-38` | `首` | `lu` | `split-schussler-series` | `medium` | `split-review` | `baxter-sagart-book, manual-review-needed, online-reference` | Draft split candidate only; keep current rendering unchanged until reviewed. |
| `draft-bs-split-16-08` | `16-08` | `16-08` | `号` | `ku` | `split-schussler-series` | `medium` | `overlap-review` | `baxter-sagart-book, manual-review-needed, online-reference` | Draft split candidate only; keep current rendering unchanged until reviewed. |
| `draft-bs-split-22-05` | `22-05` | `22-05` | `戉` | `quat` | `split-schussler-series` | `medium` | `split-review` | `baxter-sagart-book, manual-review-needed, online-reference` | Draft split candidate only; keep current rendering unchanged until reviewed. |
| `draft-bs-split-24-15` | `24-15` | `24-15` | `厂` | `ṅar` | `split-schussler-series` | `medium` | `split-review` | `baxter-sagart-book, manual-review-needed, online-reference` | Draft split candidate only; keep current rendering unchanged until reviewed. |
| `draft-bs-split-26-16` | `26-16` | `26-16` | `屖` | `ly` | `split-schussler-series` | `medium` | `overlap-review` | `baxter-sagart-book, manual-review-needed, online-reference` | Draft split candidate only; keep current rendering unchanged until reviewed. |
| `draft-bs-split-29-30` | `29-30` | `29-30` | `卽` | `tsik` | `split-schussler-series` | `medium` | `split-review` | `baxter-sagart-book, manual-review-needed, online-reference` | Draft split candidate only; keep current rendering unchanged until reviewed. |
| `draft-bs-split-36-02` | `36-02` | `36-02` | `敢` | `kam` | `split-schussler-series` | `medium` | `split-review` | `baxter-sagart-book, manual-review-needed, online-reference` | Draft split candidate only; keep current rendering unchanged until reviewed. |

## Cases where Wikiversity/B&S evidence conflicts with current rendered hierarchy

- Candidate merger groups that would conflict with current one-GSC-one-entry placement: 20

| Group | Primary GSC | Secondary GSC IDs |
| --- | --- | --- |
| `draft-bs-gsr-0961` | `04-26` | `04-29` |
| `draft-bs-gsr-0945` | `04-38` | `06-14` |
| `draft-bs-gsr-1260` | `05-03` | `08-11, 08-22` |
| `draft-bs-gsr-1062` | `05-37` | `13-74` |
| `draft-bs-gsr-1238` | `07-16` | `07-19` |
| `draft-bs-gsr-1240` | `07-33` | `28-07` |
| `draft-bs-note-0001` | `07-33` | `18-03, 18-10, 18-17` |
| `draft-bs-gsr-1041` | `13-03` | `16-08` |
| `draft-bs-gsr-1244` | `13-10` | `16-02, 16-28, 16-29` |
| `draft-bs-gsr-1154` | `13-71` | `16-36, 36-24` |
| `draft-bs-gsr-1009` | `15-07` | `27-20` |
| `draft-bs-gsr-1149` | `16-22` | `16-33` |
| `draft-bs-gsr-0013` | `16-27` | `19-22` |
| `draft-bs-gsr-0256` | `23-11` | `25-15` |
| `draft-bs-gsr-0167` | `23-12` | `25-13` |
| `draft-bs-gsr-1241` | `26-03` | `26-05, 29-14` |
| `draft-bs-gsr-0595` | `26-16` | `26-32` |
| `draft-bs-gsr-1237` | `26-18` | `26-30` |
| `draft-bs-gsr-1257` | `29-20` | `29-33, 31-22` |
| `draft-bs-gsr-0503` | `30-19` | `30-20` |

## Cases where current root transcription would change

| Group | Primary root | Affected entries (current root) | Estimated numbering impact | Recommended handling |
| --- | --- | --- | ---: | --- |
| `draft-bs-gsr-0945` | `ny` | 06-14:liṅ | 1 | `root-changing-review` |
| `draft-bs-gsr-1260` | `kyk` | 08-11:tek, 08-22:mek | 2 | `root-changing-review` |
| `draft-bs-gsr-1238` | `te` | 07-19:lay | 1 | `root-changing-review` |
| `draft-bs-gsr-1244` | `qu` | 16-02:ku, 16-28:ku, 16-29:ku | 3 | `root-changing-review` |
| `draft-bs-gsr-0256` | `kueṅ` | 25-15:quan | 1 | `root-changing-review` |
| `draft-bs-gsr-1241` | `kiy` | 29-14:nit | 1 | `root-changing-review` |
| `draft-bs-gsr-1237` | `ly` | 26-30:tsit | 1 | `root-changing-review` |
| `draft-bs-gsr-1257` | `qik` | 31-22:mit | 1 | `root-changing-review` |

## Cases where current subscript numbering might change

- Numbering impacts are not applied in this draft. Estimates above are for review planning only.

## Safe pilot cases selected for first migration pass (no moves applied yet)

| Group | Member GSC IDs | Draft note basis |
| --- | --- | --- |
| `draft-bs-gsr-0961` | `04-26, 04-29` | Both current pilot packets are headed by 止, but the subgroup containing 齒 is historically complex: secondary sources explicitly describe 止 as a later phonetic addition for that branch. |
| `draft-bs-gsr-1062` | `05-37, 13-74` | Both entries use 冒 as head graph, and lexicographic sources describe closely related derived forms such as 帽. |
| `draft-bs-gsr-1009` | `15-07, 27-20` | The pair is graphically tight but not trivial: 蟲 and 虫 can reflect script/variant layering, and the broader candidate set includes both forms. |
| `draft-bs-gsr-0503` | `30-19, 30-20` | Both series are headed by 勿 and share the same candidate character set, so the split appears editorial rather than graph-divergent in current data. |
