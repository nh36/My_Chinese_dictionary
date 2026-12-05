"""Conservative Baxter to Hill (2023) transcription, not a reconstruction.

This implements the orthographic correspondences in Hill pp. 45–48. It rejects
unknown syntax; success is not evidence that a reading belongs to a graph.
"""
import re
import unicodedata
from dataclasses import dataclass, asdict

INITIALS = {'tsrh':'tṣh','tsyh':'ch','dzr':'dẓ','tsr':'tṣ','tsy':'c','dzy':'j','trh':'ṭh','tsh':'tsh','ng':'ṅ','ny':'ñ','sy':'ś','zy':'ź','tr':'ṭ','dr':'ḍ','nr':'ṇ','sr':'ṣ','zr':'ẓ','ts':'ts','dz':'dz','kh':'kh','th':'th','ph':'ph',"'":'・','’':'・','x':'h','h':'ḫ',**{x:x for x in 'kgtdnpbmszly'}}
# Initial y is distinct: Table 3 explicitly gives yang > yaṅ.
PALATAL = {'tsy','tsyh','dzy','ny','sy','zy'}


@dataclass(frozen=True)
class Syllable:
    initial: str
    medial: str
    rounding: bool
    chongniu: bool
    nucleus: str
    coda: str
    tone: str


def convert(value):
    result = {'original': value, 'normalized_baxter': None, 'nwh': None, 'status': 'unresolved', 'rules': []}
    if value is None or not str(value).strip():
        result['status'] = 'missing'
        return result
    source = unicodedata.normalize('NFC', str(value).strip()).replace('ʼ', "'").replace('ʔ', "'").replace('’', "'")
    # Baxter 1992 prints tone letters in lowercase; accept those forms only
    # at the end of a syllable, without changing the saved original.
    if source[-1:] in ('x', 'h') and len(source) > 1:
        source = source[:-1] + source[-1].upper()
    result['normalized_baxter'] = source
    # A form with no explicit initial is potentially an omitted glottal stop.
    initial = next((i for i in sorted(INITIALS, key=len, reverse=True) if source.startswith(i)), None)
    if initial is None:
        result['reason'] = 'missing or unknown initial'
        return result
    rest = source[len(initial):]
    if not re.fullmatch(r'[jwiuoea+ɨæɛ]+(?:ng|[mnptkj])?[XH]?', rest):
        result['reason'] = 'unsupported or ambiguous rime syntax'
        return result
    tone = rest[-1] if rest[-1:] in ('X', 'H') else ''
    rime = rest[:-1] if tone else rest
    coda = next((c for c in ('ng', 'm', 'n', 'p', 't', 'k', 'j') if rime.endswith(c)), '')
    core = rime[:-len(coda)] if coda else rime
    # A coda cannot supply the nucleus. Checked syllables have no X/H.
    if not re.search(r'[iueao+ɨæɛ]', core) or (tone and coda in ('p', 't', 'k')) or 'ww' in core:
        result['reason'] = 'missing nucleus or contradictory rime/tone'
        return result
    remainder = core
    is_chongniu = remainder.startswith('ji') or remainder.startswith('jwi')
    division_medial = 'j' if remainder.startswith('j') else ''
    if division_medial:
        remainder = remainder[1:]
    rounded = remainder.startswith('w')
    if rounded:
        remainder = remainder[1:]
    if not remainder or not re.fullmatch(r'[iueao+ɨæɛ]+w?', remainder):
        result['reason'] = 'unsupported or ambiguous nucleus syntax'
        return result
    normalized_nucleus = remainder.replace('æ', 'ae').replace('ɛ', 'ea').replace('+', 'ɨ')
    result['syllable'] = asdict(Syllable(initial, division_medial, rounded, is_chongniu, normalized_nucleus, coda, tone))
    # j before the vowel signals division III; final j is a coda.
    medial = ''
    if rime.startswith('jwi'):
        medial, rime = 'ywi', rime[3:]
        result['rules'].append('rounded chongniu jwi > ywi (provisional ordering)')
    elif rime.startswith('ji'):
        medial, rime = 'yi', rime[2:]
        # In -jiw, i is the nucleus, not just a medial.
        if rime == 'w': rime = 'w'
        result['rules'].append('chongniu ji > yi')
    elif rime.startswith('j'):
        medial, rime = 'i', rime[1:]
        result['rules'].append('division III j > i')
    elif initial in PALATAL and not rime.startswith('i'):
        medial = 'i'
        result['rules'].append('palatal initial implies division III')
    if rime.endswith('ng'):
        rime = rime[:-2] + 'ṅ'
        result['rules'].append('coda ng > ṅ')
    elif rime.endswith('j'):
        rime = rime[:-1] + 'y'
        result['rules'].append('coda j > y')
    rime = rime.replace('o','ə').replace('+','ɨ').replace('æ','ae').replace('ɛ','ea')
    result['nwh'] = INITIALS[initial] + medial + rime + tone
    result['status'] = 'rule_converted'
    result['rules'].insert(0, f'initial {initial} > {INITIALS[initial]}')
    return result
