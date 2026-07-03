# Chinese bibliography citation audit

Audit of CJK-containing bibliography entries in `asia.bib` that were characters-only.

Baseline commit: `ea6ea426f05aff079d2ee1c1ff9a2edad8f4870d`
Fix applied in: `Polish Baxter-Sagart note typography and Chinese citations`

## Policy applied

- Author names: pinyin + characters, Chinese order (surname first), with tone marks (consistent with existing project style in asia.bib).
- Article/book titles: characters + pinyin + English translation in brackets.
- Journal/publisher: characters + pinyin (no English translation required for journal/publisher names).
- Book series, edition labels, and thesis type fields: characters + pinyin.
- Supervisor note: pinyin + characters.
- Place of publication: English or established romanization (Taipei, Shanghai, Guangzhou).

## Entries fixed

### `Ji2014Shuowen` — @Book

**Original problem**: All fields (author, title, edition, publisher, address) were Chinese characters only.

| Field | Before | After |
|---|---|---|
| author | 季旭昇 | Jì Xùshēng 季旭昇 |
| title | 說文新證 | Shuōwén xīnzhèng 說文新證 [New Evidence for the Shuowen] |
| edition | 修訂本 | Xiūdìng běn 修訂本 [revised edition] |
| publisher | 藝文印書館 | Yìwén Yìnshūguǎn 藝文印書館 |
| address | 臺北 | Táiběi 臺北 |

- Pinyin added: ✓
- English translation added: ✓ (title and edition)
- Translation needs human review: no (straightforward bibliographic terms)

### `Ying2023ZhouPhonology` — @MastersThesis

**Original problem**: All fields (author, title, institution, type, note) were Chinese characters only.

| Field | Before | After |
|---|---|---|
| author | 應金琦 | Yīng Jīnqí 應金琦 |
| title | 西周金文所見周代語音信息考察 | Xī Zhōu jīnwén suǒjiàn Zhōudài yǔyīn xìnxī kǎochá 西周金文所見周代語音信息考察 [An Investigation of Zhou Phonological Evidence in Western Zhou Bronze Inscriptions] |
| institution | 復旦大學出土文獻與古文字研究中心 | Fùdàn Dàxué Chūtǔ Wénxiàn yǔ Gǔwénzì Yánjiū Zhōngxīn 復旦大學出土文獻與古文字研究中心 [Center for Research in Excavated Documents and Ancient Scripts, Fudan University] |
| type | 碩士學位論文 | Shuòshì xuéwèi lùnwén 碩士學位論文 [Master's thesis] |
| note | 指導教師：鄔可晶 | Zhǐdǎo jiàoshī 指導教師: Wū Kějīng 鄔可晶 [Supervisor: Wu Kejing] |

- Pinyin added: ✓
- English translation added: ✓ (title, institution, thesis type, supervisor note)
- Translation needs human review: no (standard institutional and academic terms)

### `Li1998NanyueTally` — @InCollection

**Original problem**: Author, title, booktitle, publisher, and address were characters only.

| Field | Before | After |
|---|---|---|
| author | 李家浩 | Lǐ Jiāhào 李家浩 |
| title | 南越王墓車駟虎節銘文考釋——戰國符節銘文研究之四 | Nányuèwáng mù chēsì hǔjié míngwén kǎoshì---Zhànguó fújié míngwén yánjiū zhī sì 南越王墓車駟虎節銘文考釋——戰國符節銘文研究之四 [Interpretation of the Tiger-Tally Inscription from the Nanyue Royal Tomb: Studies in Warring States Tally Inscriptions, No. 4] |
| booktitle | 容庚先生百年誕辰紀念文集 | Róng Gēng xiānsheng bǎinián dànchén jìniàn wénjí 容庚先生百年誕辰紀念文集 [Collected Essays in Commemoration of the Centenary of Mr. Rong Geng] |
| publisher | 廣東人民出版社 | Guǎngdōng Rénmín Chūbǎnshè 廣東人民出版社 |
| address | 廣州 | Guǎngzhōu 廣州 |

- Pinyin added: ✓
- English translation added: ✓ (title and booktitle)
- Translation needs human review: minor — "虎節" could be "tiger tally" or "tiger-shaped tally"; interpretation follows Li Jiahao's usage.

### `Xu2022ShangchengPi` — @Article

**Original problem**: Author, title, and journaltitle were characters only.

| Field | Before | After |
|---|---|---|
| author | 徐俊剛 | Xú Jùngāng 徐俊剛 |
| title | 四年上成氏府假令鈹考 | Sì nián shàngchéng shìfǔ jiǎlìng pī kǎo 四年上成氏府假令鈹考 [A Study of the "Fourth-Year Shangcheng Commandery Proxy-Command" Spear Point] |
| journaltitle | 出土文獻 | Chūtǔ Wénxiàn 出土文獻 [Excavated Documents] |

- Pinyin added: ✓
- English translation added: ✓ (title and journal)
- Translation needs human review: yes — the title is a technical epigraphic reading of a bronze inscription; the English translation is provisional and should be checked against how Jinqi Ying or other specialists render this inscription label.

### `He2025SpecialPhonology` — @Misc

**Original problem**: Author and title were characters only.

| Field | Before | After |
|---|---|---|
| author | 何鳴飛 | Hé Míngfēi 何鳴飛 |
| title | 特殊語音現象與古文字聲符分析 | Tèshū yǔyīn xiànxiàng yǔ gǔwénzì shēngfú fēnxī 特殊語音現象與古文字聲符分析 [Special Phonological Phenomena and Analysis of Phonetic Components in Ancient Scripts] |

- Pinyin added: ✓
- English translation added: ✓ (title)
- Translation needs human review: no (standard descriptive title)
- Note: full publication details for this item were not securely located (per existing bib note); the author name pinyin is verified, but other bibliographic fields remain provisional.

## Other CJK entries in asia.bib

The broader asia.bib contains many CJK-containing entries (Li1974, Bai1931, Bai2011, etc.) that already follow the project's bilingual format (pinyin + characters). Those were not modified in this pass.

## Remaining items needing attention

- `Xu2022ShangchengPi` title translation: confirm with a specialist.
- `He2025SpecialPhonology` full publication details: still unknown; the bib note already flags this.
