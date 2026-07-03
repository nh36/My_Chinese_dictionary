# Chinese bibliography citation audit

Audit of CJK-containing bibliography entries in `asia.bib` that were characters-only.
Updated in repair pass after `ceafa4fd0` to conform with Nathan's bibliography guidance.

## Policy applied (per Nathan's guidance)

- Author names: **no tone marks**; pinyin first, then characters; Chinese order (surname first).
  Example: `Ji Xusheng 季旭昇` (not `Jì Xùshēng 季旭昇`).
- Article/book titles: characters + pinyin + English translation in brackets.
  Tone marks in titles are permitted but must be consistent; in this pass tone marks were removed
  for consistency with the no-tone-marks convention chosen for these entries.
- Journal titles: characters + pinyin (no English translation required).
  Example: `出土文獻 Chutu Wenxian` (not `Chūtǔ Wénxiàn 出土文獻 [Excavated Documents]`).
- Publisher names: characters + pinyin (no English translation required).
  Example: `廣東人民出版社 Guangdong Renmin Chubanshe`.
- Place of publication: English/established romanization (`Taipei`, `Shanghai`, `Guangzhou`).
- Supervisor note: plain prose with characters, no pinyin decoration required.

## Entries fixed

### `Ji2014Shuowen` — @Book

| Field | Before (ceafa4f — wrong) | After (repair — correct) |
|---|---|---|
| author | Jì Xùshēng 季旭昇 | Ji Xusheng 季旭昇 |
| title | Shuōwén xīnzhèng 說文新證 [New Evidence for the Shuowen] | Shuowen xinzheng 說文新證 [New Evidence for the Shuowen] |
| edition | Xiūdìng běn 修訂本 [revised edition] | Xiuding ben 修訂本 [revised edition] |
| publisher | Yìwén Yìnshūguǎn 藝文印書館 | 藝文印書館 Yiwen Yinshuguan |
| address | Táiběi 臺北 | Taipei |

Changes: tone marks removed from author; title pinyin tone marks removed; publisher and address format corrected to characters-first; address simplified to English.

### `Ying2023ZhouPhonology` — @MastersThesis

| Field | Before (wrong) | After (correct) |
|---|---|---|
| author | Yīng Jīnqí 應金琦 | Ying Jinqi 應金琦 |
| title pinyin | Xī Zhōu jīnwén suǒjiàn... | Xi Zhou jinwen suojian... |
| institution | Fùdàn Dàxué... 復旦大學... [Center...] | 復旦大學出土文獻與古文字研究中心 Fudan Daxue... [Center...] |
| type | Shuòshì xuéwèi lùnwén 碩士學位論文 [Master's thesis] | 碩士學位論文 [Master's thesis] |
| address | Shànghǎi 上海 | Shanghai |
| note | Zhǐdǎo jiàoshī 指導教師: Wū Kějīng 鄔可晶... | Supervisor: Wu Kejing 鄔可晶 |

Changes: tone marks removed from author; institution format corrected to characters-first; address simplified; supervisor note simplified.

### `Li1998NanyueTally` — @InCollection

| Field | Before (wrong) | After (correct) |
|---|---|---|
| author | Lǐ Jiāhào 李家浩 | Li Jiahao 李家浩 |
| title pinyin | Nányuèwáng mù... | Nanyuewang mu... |
| booktitle pinyin | Róng Gēng... | Rong Geng... |
| publisher | Guǎngdōng Rénmín Chūbǎnshè 廣東人民出版社 | 廣東人民出版社 Guangdong Renmin Chubanshe |
| address | Guǎngzhōu 廣州 | Guangzhou |

Changes: tone marks removed from author; title/booktitle pinyin tone marks removed; publisher format corrected to characters-first; address simplified.

- Title translation needs human review: the rendering of 虎節 as "Tiger-Tally" is provisional.

### `Xu2022ShangchengPi` — @Article

| Field | Before (wrong) | After (correct) |
|---|---|---|
| author | Xú Jùngāng 徐俊剛 | Xu Jungang 徐俊剛 |
| title pinyin | Sì nián shàngchéng... | Si nian shangcheng... |
| journaltitle | Chūtǔ Wénxiàn 出土文獻 [Excavated Documents] | 出土文獻 Chutu Wenxian |

Changes: tone marks removed; journaltitle corrected to characters-first format without English translation.

- Title translation `[A Study of the "Fourth-Year Shangcheng Commandery Proxy-Command" Spear Point]` is provisional; confirm with specialist.

### `He2025SpecialPhonology` — @Misc

| Field | Before (wrong) | After (correct) |
|---|---|---|
| author | Hé Míngfēi 何鳴飛 | He Mingfei 何鳴飛 |
| title pinyin | Tèshū yǔyīn xiànxiàng... | Teshu yuyin xianxiang... |

Changes: tone marks removed from author and title pinyin.

- Full publication details still unknown (per existing note).

## Lint enforcement

`test_chinese_author_fields_have_no_tone_marks` in `tests/test_pilot_regressions.py` now checks
that the five fixed entries have no tone-marked vowels (āáǎàēéěè…) in their author fields.

## Remaining items needing attention

- `Xu2022ShangchengPi` title translation: confirm with a specialist.
- `He2025SpecialPhonology` full publication details: still unknown.
- Other CJK entries in asia.bib (Li1974, Bai1931, etc.) already follow the project's mixed-format
  convention and were not modified. They use tone marks in author names; this is a pre-existing
  inconsistency that should be addressed in a future bibliography-wide normalisation pass.
