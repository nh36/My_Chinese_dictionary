"""Conservative Baxter to Hill (2023) transcription, not a reconstruction.

This implements the orthographic correspondences in Hill pp. 45–48. It rejects
unknown syntax; success is not evidence that a reading belongs to a graph.
"""
import re
import unicodedata
from dataclasses import dataclass, asdict

INITIALS = {'tsrh':'tṣh','tsyh':'ch','dzr':'dẓ','tsr':'tṣ','tsy':'c','dzy':'j','trh':'ṭh','tsh':'tsh','ng':'ṅ','ny':'ñ','sy':'ś','zy':'ź','tr':'ṭ','dr':'ḍ','nr':'ṇ','sr':'ṣ','zr':'ẓ','ts':'ts','dz':'dz','kh':'kh','th':'th','ph':'ph',"'":'・','’':'・','x':'h','h':'ḫ',**{x:x for x in 'kgtdnpbmszly'}}
PALATAL = {'tsy','tsyh','dzy','ny','sy','zy'}


@dataclass(frozen=True)
class Syllable:
    initial: str
    division: int | None
    rounding: bool
    chongniu_rank: int | None
    nucleus: str
    coda: str
    tone: str


def convert(value, *, published=False, chongniu_rank=None):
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
    encoded_rank_iv = remainder.startswith(('ji', 'jwi'))
    is_chongniu = encoded_rank_iv and chongniu_rank in (None, 4)
    division_medial = 'j' if remainder.startswith('j') else ''
    if division_medial:
        remainder = remainder[1:]
    rounded = remainder.startswith('w')
    if rounded:
        remainder = remainder[1:]
    if not remainder or not re.fullmatch(r'[iueao+ɨæɛ]+w?', remainder):
        result['reason'] = 'unsupported or ambiguous nucleus syntax'
        return result
    vowels = str.maketrans({'æ': 'ae', 'ɛ': 'ea', '+': 'ɨ', 'o': 'ə'})
    if chongniu_rank == 4 and not encoded_rank_iv:
        result['reason'] = 'rank IV is not encoded by this source spelling'
        return result
    division = 3 if division_medial or initial in PALATAL or initial == 'y' else None
    syllable = Syllable(
        INITIALS[initial], division, rounded, 4 if is_chongniu else None,
        remainder.translate(vowels), {'ng': 'ṅ', 'j': 'y'}.get(coda, coda), tone)
    result['syllable'] = asdict(syllable)
    rounding = 'w' if syllable.rounding else ''
    if syllable.chongniu_rank == 4:
        medial = 'y' + rounding
        result['rules'].append('rounded chongniu jwi > ywi (provisional ordering)' if rounding else 'chongniu ji > yi')
    elif division_medial:
        medial = 'i' + rounding
        result['rules'].append('division III j > i')
    elif (initial in PALATAL or (initial == 'y' and not published)) and not rime.startswith('i'):
        medial = 'i' + rounding
        result['rules'].append('implicit division III > i')
    else:
        medial = rounding
    if coda == 'ng':
        result['rules'].append('coda ng > ṅ')
    elif coda == 'j':
        result['rules'].append('coda j > y')
    result['nwh'] = syllable.initial + medial + syllable.nucleus + syllable.coda + syllable.tone
    result['status'] = 'rule_converted'
    result['rules'].insert(0, f'initial {initial} > {INITIALS[initial]}')
    return result


def reverse(value):
    """Find normalized Baxter spellings supported by the forward rules.

    Alternatives are retained: the transcription alone need not identify a
    division, and vowel spellings such as æ/ae have already been normalized.
    An empty result is unresolved, not proof that the form is impossible.
    """
    original = value
    if value is None or not str(value).strip():
        return {'original': original, 'status': 'missing', 'alternatives': []}
    target = unicodedata.normalize('NFC', str(value).strip())
    candidates = set()
    for initial, hill_initial in INITIALS.items():
        if initial == '’' or not target.startswith(hill_initial):
            continue
        rest = target[len(hill_initial):]
        modes = [('', rest)]
        if rest.startswith('ywi'):
            modes.append(('jwi', rest[3:]))
        if rest.startswith('yi'):
            modes.append(('ji', rest[2:]))
        if rest.startswith('i'):
            modes.append(('j', rest[1:]))
            if initial in PALATAL or initial == 'y':
                modes.append(('', rest[1:]))
        for prefix, tail in modes:
            tail = tail.replace('ṅ', 'ng').replace('ə', 'o').replace('ɨ', '+')
            tone = tail[-1] if tail[-1:] in ('X', 'H') else ''
            body = tail[:-1] if tone else tail
            if body.endswith('y'):
                body = body[:-1] + 'j'
            candidate = initial + prefix + body + tone
            result = convert(candidate)
            if result['status'] == 'rule_converted' and result['nwh'] == target:
                candidates.add(result['normalized_baxter'])
    alternatives = sorted(candidates)
    return {'original': original, 'status': ('unique' if len(alternatives) == 1 else 'ambiguous' if alternatives else 'unresolved'), 'alternatives': alternatives}
