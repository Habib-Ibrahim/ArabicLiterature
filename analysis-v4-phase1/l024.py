"""L02.4. Restore the lām of لله, فلله and ولله in AAW2 v4 Phase I.

The automatic rule selects an existing exact triple. A separate table pins
reviewed emphatic readings and holds to one-based positions in this release.
The source is never respelled. Run with the site root and a new output file.
"""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import gzip
import json
import l02

VERSION = "4.0-phase1+L02.4"
PRIOR = "e29bda4330c23861ee7b4796904c5c3e512b22d7280975ae124757ffb19c9cb3"
MUSHAF = "openiti_7aa5668ae4b76417864ba51f"
SOURCE_SHA = "1cc5a75239875040b644a6a3be7ce9edc22ceb894cb2fa4729ef2641a337c913"
REFERENCE_SHA = "dcb44644c7bf37e573589a27f2f243d0c679bfed3dba2c92bfe2c8d9d887cec8"
FORMS = {"لله": ("", ""), "فلله": ("ف@", "FA@"), "ولله": ("و@", "WAW@")}
# Preserve AAW2's shadda followed by fatha, including where both Unicode
# orders exist in the original pool. The order of pool entries is immaterial.
DIVINE = "اللَّه"

# Source ID -> (digest of the reviewed windows, reason -> ordinals).
# Each window contains the ordinal, token and up to six tokens per side
# within the same passage. Only explicit "emphatic" entries add readings.
REVIEW = {
    "openiti_03ddd2414124b8cb1da6fe3f": ("d5466ff1dd49f60b7b7a620b228761f036e5dcf6c5de04dc2a060dcbb9d9910d", {
        "possible personal name": [118010],
    }),
    "openiti_1025712f724d39afbc48d736": ("50ab4776fd0eda638157e4012bc0125422436533a7cc3d78d91304a710f104c7", {
        "blessing formula": [750981],
        "emphatic أحب": [924116],
        "emphatic أوسع": [366472],
        "uncertain construction": [13887],
    }),
    "openiti_1143519bd116ddffe4ac0db1": ("507e3be219fa5675984c894e760225a5cc620ace8ab5dc4b6e1702b83968d9d7", {
        "oath or cited formula": [266360],
    }),
    "openiti_11b3fc897de0b614c059c640": ("4deec53ccb13c542609fa2f769c2c768ea19b7210fd4780e63223a2af95ed375", {
        "emphatic أشد أذنا": [1366600, 1367110],
        "emphatic أشد فرحا": [452540, 573054, 706052, 1020509, 1024763],
        "emphatic أفرح": [220496, 220615, 579346, 631423],
        "emphatic أقدر": [934827, 1259899, 1260235],
        "uncertain construction": [1154913],
    }),
    "openiti_11c4aec5c7a22f3da1306c7d": ("a0e98d1b12370860ea32ca68ef666126fdab3e2432ea0d85dd38b688c3bfdb5f", {
        "emphatic أرحم": [1390],
        "emphatic أشد له": [9060],
    }),
    "openiti_12a5c0beb93842e73637b901": ("2691d8f6ac4fc120cfe89423f1c9396b082c38fbf5b60ff68ae5a6fb5528f398", {
        "possible missing alif": [214928],
    }),
    "openiti_19587eaac64312f192829b02": ("28a87256a4887a49072f7fdd7d662751dd8478ff3d45d127f2214ba58703df78", {
        "oath or cited formula": [165294],
    }),
    "openiti_207016c510b776569b605523": ("f35bea2bfd05f702b4f68c9591eb5c5f446445bbe74473d3c3962ce90cc6b0fb", {
        "emphatic أشد فرحا": [776],
    }),
    "openiti_21f48dad8084d8ca5efb0ecf": ("c243a9ac55836560823173b7b98f04ccd5d8d3ff35fe2caa5fb2b8f718509fd0", {
        "blessing formula": [8930, 9776, 9827],
        "possible personal name": [4424, 6987],
    }),
    "openiti_2626c1063748557aaa30a05f": ("2433218232b431f3d0d8c685f3965cf367bce0b9a1067981ca029b2d29ddc3ec", {
        "possible missing alif": [126561],
    }),
    "openiti_2f6a561b23be4724cf348d33": ("8c4017eb401b127ada0efb4d32567f3cadbd4648fc5ac9544dfc751a23c30474", {
        "possible missing alif": [110898],
    }),
    "openiti_300d10feb2c33add27970540": ("d441d0c8ffdc2ccdf41746a377f28b7467b22e3bc0d38fca6783bcdc6cd2e607", {
        "blessing formula": [177376, 388008, 509839, 512941],
        "possible personal name": [133894, 704461, 752842, 759739, 761222],
    }),
    "openiti_359b56d5f9eb46cdd1e4b4c8": ("47795c53d7be35dfad15884ab29375268fb6a64066954e92a76a98abf1bb48f9", {
        "emphatic أحق": [676261],
        "emphatic أقدر": [675293],
        "emphatic ارحم": [795080],
        "emphatic اقدر": [676378],
        "possible missing alif": [216287, 810738],
    }),
    "openiti_3ce9781b7b19460273f5c901": ("89e9b8cc22314c4e7ccf156ec45d9760afa71948ce0a741cd99f239a14647435", {
        "possible missing alif": [2098],
    }),
    "openiti_427fa04ee119827ddacb0935": ("b6715a4eb702f96f3be8e144645dc1f376d1a112391274bc1e633d5df9cc3b1f", {
        "emphatic أرحم": [440321],
        "emphatic أشد فرحا": [438801, 438891, 439016, 439044, 439112, 439223, 439278, 439353],
        "emphatic أفرح": [438740],
        "emphatic أقدر": [270687, 270769],
        "uncertain construction": [170383],
    }),
    "openiti_42800f0ead7de73b3179db86": ("790b90076a0d073639557493f424a6af84e13c84f5ba1a3d636058477b4abb33", {
        "possible missing alif": [71669],
        "uncertain construction": [191421],
    }),
    "openiti_45606ce27d81585425a7689f": ("c1ac6644ae303cb642e74b88b75f601b9acc8142db5f6cc10a98bf72fc5ea07a", {
        "possible missing alif": [3225, 17392, 57377, 74919],
        "possible personal name": [29116, 34849, 76396, 78176],
        "separated alif": [113284],
    }),
    "openiti_469792a2acfe05fdaaeb8510": ("994bf0371cebfd7a47f84a5e236f80700127b0ef63b5ced4b7027795f7088b57", {
        "possible personal name": [78277],
    }),
    "openiti_46e258eeba36460f63455f62": ("df5240f6e5bbf479ca66587b38e97d694d64d580fdd01f77cd1811d41a189275", {
        "possible missing alif": [83846],
    }),
    "openiti_4a7cf86f28520430d91baaf2": ("bf4c59edd55fa87274b21367642f53981beeeafe50faa2e59868f21aed5621e2", {
        "separated alif": [6577],
    }),
    "openiti_4ab49abcce551670919f718a": ("c4f350c7e68b837dbf9020be8fcfb6c0be48cd6555de450003a1d938e68b94a7", {
        "emphatic أحب": [6952],
        "emphatic أرحم": [991, 1196, 1236, 1991],
    }),
    "openiti_59aba8ab8493da7b962cb314": ("0bb29fe74178b029170cf31f35b25792e308e42185e4e187f438ed37ca6e5ad1", {
        "oath or cited formula": [74222, 173884],
    }),
    "openiti_5ff2cf1bbf8ed397f75261e8": ("5a4ba4aabec2dd93f3886f2a0f3fddbd0b2a7828365557ecb526a83d022db9f2", {
        "possible missing alif": [55856],
    }),
    "openiti_62632ff67221321eaee9ddf3": ("1a67cb44502be8a184a044fbdda8fa007e9eab2c6108e01cdc8ab168cad5aa97", {
        "blessing formula": [16551],
        "oath or cited formula": [260407, 262092],
        "possible missing alif": [187405, 201968],
        "possible personal name": [148631, 149641, 158238, 166037, 198786, 212529, 228065],
    }),
    "openiti_636c9cf58c6b499e06ca96fe": ("77fadb55e0552ee90637f19298873c20fcf488cb8d3c6d5dc805ffaecac4430d", {
        "emphatic أفرح": [460698, 460761, 714553],
        "possible missing alif": [446324, 461848],
    }),
    "openiti_66d2b17af27fe3dd915253af": ("0bbee5d23e6b766bd64fa563ac28d27171f64fe71599833bcebf3697fc8d08fe", {
        "possible missing alif": [7509],
    }),
    "openiti_679b21e4d72428580ca52e3e": ("219593b6d1f2ef098b5200960279a392e013f5a62be4491586d0fb75d833cc7d", {
        "uncertain construction": [53138],
    }),
    "openiti_6b10f43a1c79910419e844e6": ("1b1087fa3372c7432b62c2c8e43c9a646160978bd3aef981a26f249a73061e0e", {
        "blessing formula": [90907],
        "possible missing alif": [164434],
    }),
    "openiti_6b7389b5ef2e788d12b69cdc": ("191fe136e6edf4892fedaad23e9a18521ec9fc94554fa21cba8179399f229616", {
        "possible personal name": [9280],
    }),
    "openiti_74f2aca44fe34de35317ae40": ("dbccad0265e4cf62290b55101771e7220c04d246cf9a173e363270ce5175fd72", {
        "possible missing alif": [26563, 75473],
        "possible personal name": [5236],
    }),
    "openiti_7a1cec38e6bed50b25f4b160": ("c1abc251e126e749f75c412f39201c834b3ed73167ebed0be5b704d25fc657d4", {
        "possible missing alif": [43173, 100018, 111505, 134292],
    }),
    "openiti_7ab3fb33f4b5faac2f31ebc5": ("ad83fae2c71b7fef13a225b05017cc8f91557f146cda932c9bf9041057f2bcda", {
        "emphatic أوسع": [8522],
    }),
    "openiti_827008b53fb72dadac8a4fd4": ("28655f630775e80ce45c9461652d2db10accb165ffc8719d84d46cdf137cac48", {
        "blessing formula": [209267, 900526],
        "possible missing alif": [1684, 161886, 841270, 841276, 1024846],
        "uncertain construction": [315413, 1077374, 1097047, 1322576, 1993247],
    }),
    "openiti_842509a337b75e31c9d2cd0d": ("ca514564c090cd5edd4684462c1a00dd92275350ec6d733436daef7310301696", {
        "possible missing alif": [95351],
        "uncertain construction": [175125, 175130],
    }),
    "openiti_84735425f20cc62d49e70012": ("67f4426ad546e43d41dcfb0b5df68f6d5fa4a2cc9c596a6da2750197c51f5f2d", {
        "blessing formula": [21595, 21701],
    }),
    "openiti_9021275555ca51e47da153c1": ("e642d994bd106f03f0842ada47ca0d10fbcd996f0802299304cb387a8821078f", {
        "possible missing alif": [18177, 135357],
    }),
    "openiti_94d6e6a31e10552bebee6b3b": ("8825d165608f9a89e2c7b802d474021cbc450d86fa83d18f293b8d5783789a7d", {
        "emphatic أرحم": [443517],
        "emphatic أفرح": [463769],
    }),
    "openiti_98face7fbe04c14585d589a8": ("1d18f23c96cb15c378f66e1e43399d541a7f0dfd388767cc6f1f04829af6b20a", {
        "emphatic أوسع": [234573],
        "possible personal name": [252700, 401800],
    }),
    "openiti_a16bc6eaabf8738b2a0cc66d": ("ea8bb5acb41d71054ca32ce0a878299421364ff07d5f9cbda49fc4e8c5ebd9cd", {
        "possible missing alif": [14413],
        "possible personal name": [8959, 11480, 14825, 25189],
    }),
    "openiti_a1c03a0912565644b23bc2bd": ("3795bdedd1c49f82c70147b72a39efe5fbe96b23b0865f5f40729a69ec4743e7", {
        "possible personal name": [3013],
    }),
    "openiti_a33898f7696891e62dd2bc20": ("a2d15064072b3713828e07efa81b6b36e9a477ac19fc03d84a1d6ad6392d33f4", {
        "possible missing alif": [49357],
        "possible personal name": [66929, 121796],
        "uncertain construction": [257835, 257932],
    }),
    "openiti_a3f6af58ee65083fa6bce299": ("cdffcb2ac93e7c1b73a409c670e51ad618e9ef15e1bca7e2281b001072980211", {
        "possible missing alif": [124268],
    }),
    "openiti_a6283e5de7d23a360066e861": ("d9abebafbcaaca5810aa09739d000dbbdfd4148a788bad0f4975426596342162", {
        "possible missing alif": [176207],
    }),
    "openiti_a7a3a3456dc85e92b083a83c": ("5743a65ef9b40f3a5afd7216df9137e0806ef1eea654f72eb61e116218108470", {
        "separated alif": [11783, 12085, 14318],
    }),
    "openiti_a8b5240234d928a54041d825": ("0e1c71a337264e05013f6257859c8ccbe6e1c281ee22402cb1ffe9923bcc1f86", {
        "uncertain construction": [772],
    }),
    "openiti_ab05e09fd87b27ff932fa02d": ("b637b4f6b35493117f054e452d70e7ce5ee090d380da33761754ab2415bbfc0a", {
        "emphatic أحب": [8449],
    }),
    "openiti_ab46a3c2ab6b73204a76b338": ("1eb6d2aa60a30df5db971ca69b1898e4598a762f4ad3b9bd954bf98f8f38a33b", {
        "emphatic خير": [19227],
    }),
    "openiti_b0570628712348c7b5ad6825": ("dbc006272e211a9ed2eeffab0ef8ba23144e8e5b036741f3c262eb8c8007b184", {
        "emphatic ارحم": [56770],
        "possible personal name": [31065],
    }),
    "openiti_bc68babec60988f4e0d73d98": ("6756b15758458159f575896540030e14e70cf7d274f609bf6d9cc2c1688db53c", {
        "emphatic أفرح": [232339, 334080],
        "emphatic أقدر": [184844],
        "possible personal name": [214537],
    }),
    "openiti_c0aa809110030ec8b90c68af": ("42dbbd584686533a4f801b27d4a76a7e309624445c0376e716d2165ec7d46dd7", {
        "possible missing alif": [27998],
    }),
    "openiti_c0fdd7c4b90fda9fbd6d338f": ("820c75ac3ff20a54ec7c1f11495d4b881653779e9c159eec67ad0cf56e60cf1d", {
        "possible missing alif": [107181],
    }),
    "openiti_c2a417c071f8726af137518d": ("1b03e6600a3485fa9426c062494011bbb325ba168f59e646bbae02c4b31ebc6b", {
        "possible missing alif": [511308, 511311],
    }),
    "openiti_c5b2ae3592b8cf316fcde947": ("9809542b4eabb2ae03fd47a8a75f42f6570ebd189f4d8fb3b382b1bff210eaad", {
        "possible missing alif": [126126],
        "separated alif": [105506],
    }),
    "openiti_c7c05d493d9a5a93fc790e55": ("ef03f288fecab1ed7d6ae0fec08f6f3ce1bc7cd53a07a2e53d0b2110620b7038", {
        "possible missing alif": [513138, 629595],
        "uncertain construction": [169129],
    }),
    "openiti_c9e04f6cec1c5c882179fae7": ("1b8d3d617908960fa96b134f5802fdbd1ce9a5df3a04d6156e87ab817f5cfe0b", {
        "possible personal name": [4276],
    }),
    "openiti_ca15256eeda9811a7de03900": ("6c38059ec17740195fc6ce82ee7ec7ad56030e512d5e8e5affd76cf36f1a1805", {
        "possible missing alif": [42335, 87772, 192933],
    }),
    "openiti_ca52a3722c29631c4da8b73b": ("3383ef49d712c6ca3a50abc537802f0abbc847b2f045ae866d741276688b53a8", {
        "blessing formula": [20526],
    }),
    "openiti_ce403956348d581fdbd7c26b": ("d665eff7da4e955fe47924198705498561ae20aa3d849b143d52c803c90e08b7", {
        "possible missing alif": [1413],
        "uncertain construction": [5651],
    }),
    "openiti_d2d261c4542218c24b211630": ("624219bc532c56c73b03f8e765c3f86a88c03c2ff7456c0dc5f0f47e4cea49d8", {
        "blessing formula": [16231],
        "possible missing alif": [14997, 23957],
    }),
    "openiti_d9c0ff62df9a4b7228f75b01": ("d861d1bea64114e10202078673056bcf2bbc592c62555fd829941cab5a3aa8cc", {
        "possible missing alif": [103336],
        "possible personal name": [92112],
        "uncertain construction": [120897],
    }),
    "openiti_dbedaf0b2ea75c9484b76f55": ("462ec228c62063517eedf072bd638aaf085ac263ec21b527d23ac99f88c25e2c", {
        "possible personal name": [196, 636],
    }),
    "openiti_ed83b0b54b328d1e79b76bae": ("ae687bd3945c30e1e1a753b69b27212da6e54ca98b5ac5c512479afc176d39af", {
        "possible missing alif": [103, 108533],
        "possible personal name": [190071],
    }),
    "openiti_efc25e7f1a88eba1aef96824": ("aed0a20e7eda07f2d216d569b151f44a0a6321ac465efdd9ef0d7a34f20bc230", {
        "uncertain construction": [20109],
    }),
    "openiti_f00326d867408dcb2887f83e": ("7db8c2061df13f5ba942ca7b73af38fdae4610b9428e68d2cb54c544015d4820", {
        "emphatic أشد نقمة": [1207516],
        "possible missing alif": [744234],
        "possible personal name": [751283],
        "uncertain construction": [1221607],
    }),
    "openiti_f01569056a641b76e93365c1": ("042714b64e59942af0df84b43f3f72da46747fe95d36c86c7e98bf02befebf4c", {
        "emphatic أفرح": [5611],
    }),
    "openiti_f603873711af4b4f74e5cbe9": ("862e6d6153632d687dcb7a57bff688b9534c4712e3e8d5b99c301fde9a6466f1", {
        "emphatic أرحم": [64207],
    }),
}


def triple(surface, emphatic=False):
    """Use only the three contracted spellings. Never normalize the input."""
    if surface not in FORMS:
        return None
    prefix, tag = FORMS[surface]
    lam = "lamibt" if emphatic else "hrfgrr"
    return prefix+"ل@"+DIVINE, prefix+"ل@أله", tag+lam+"@ismAll"


def decide(surface, pool, review=None):
    if surface not in FORMS:
        return None, "outside scope", None, None
    if review:
        if not review.startswith("emphatic "):
            return None, review, None, None
        target = triple(surface, True)
        l02.require(target not in pool, "Emphatic candidate inventory changed")
        return "lillah.emphatic", review, target, "supplement"
    target = triple(surface)
    if pool.count(target) != 1:
        return None, "no unique exact candidate", None, None
    return "lillah.prep", "contracted preposition and divine name", target, "native"


def exceptions(wid):
    by_ordinal = {}
    for reason, positions in REVIEW.get(wid, (None, {}))[1].items():
        for position in positions:
            l02.require(position > 0 and position not in by_ordinal, wid)
            by_ordinal[position] = reason
    return by_ordinal


def scan(job):
    site, work, entry, paired, blocked = job
    wid = work["id"]
    name = wid + ".json.gz"
    l02.require(entry["file"] == name and paired["url"] == "./analysis-candidates-v4/" + name, wid)
    selected = l02.read_gz(site / "analysis-v4-phase1" / name, entry["sha256"])
    l02.check_base(wid, selected, work)
    native = l02.read_gz(site / "analysis-candidates-v4" / name, paired["candidate_sha256"])
    for k in ("source_sha256", "token_count"):
        l02.require(entry[k] == paired[k] == work[k] == native["work"][k], wid)
    l02.require(native["work"]["id"] == wid and len(native["tokens"]) == work["token_count"], wid)
    st = selected["analysis_table"]
    nt = native["analysis_table"]
    groups, holds = defaultdict(list), defaultdict(list)
    checked = n = kept = 0
    reference, windows = [], []
    reviews = exceptions(wid)
    if wid == MUSHAF:
        l02.require(work["source_sha256"] == SOURCE_SHA, "Unexpected Muṣḥaf source")
    for start in range(0, work["passage_count"], 32):
        chunk = site / "data" / wid / (str(start) + ".json.gz")
        for passage in json.loads(gzip.decompress(chunk.read_bytes())):
            words = [x for _,x in passage["tokens"]]
            for j,(ordinal, surface) in enumerate(passage["tokens"]):
                p, form, old = native["tokens"][n]
                si = selected["selected"][n]
                n += 1
                l02.require(n == ordinal and (st[si] if si >= 0 else None) ==
                            (nt[old] if old >= 0 else None), wid)
                if surface not in FORMS:
                    continue
                checked += 1
                l02.require(n not in blocked and 0 <= p < len(native["candidate_pools"]), wid)
                codes = native["candidate_pools"][p]
                l02.require(old in codes or old == -1 and not codes, wid)
                before = l02.reading(st, si)
                pool = [l02.reading(nt, i) for i in codes]
                reason = reviews.get(n)
                if reason:
                    windows.append([n, surface, words[max(0,j-6):j], words[j+1:j+7]])
                family, basis, target, origin = decide(surface, pool, reason)
                if wid == MUSHAF:
                    l02.require(origin == "native" and not reason, "Unexpected Muṣḥaf exception")
                    reference.append([n, surface, target])
                if not target:
                    holds[(surface,basis)].append(n)
                    continue
                if before == target:
                    kept += 1
                else:
                    groups[(surface,before,target,family,origin,basis)].append(n)
    l02.require(n == work["token_count"], wid)
    if wid == MUSHAF:
        serial = json.dumps(reference, ensure_ascii=False, separators=(",",":")).encode()
        l02.require(len(reference) == 149 and l02.digest(serial) == REFERENCE_SHA, "Muṣḥaf alignment changed")
    if reviews:
        serial = json.dumps(windows, ensure_ascii=False, separators=(",",":")).encode()
        l02.require(len(windows) == len(reviews) and l02.digest(serial) == REVIEW[wid][0],
                    "Reviewed context changed in " + wid)
    return wid, checked, kept, groups, holds


def combine(parent, scans):
    patch = json.loads(parent)
    l02.require(l02.digest(parent) == PRIOR and patch["version"] == "4.0-phase1+L02.3", "Wrong parent")
    tally = Counter(checked=0, changed=0, native=0, supplement=0, filled=0,
                    changed_works=0, preserved=0, held=0)
    codes = {}
    held = {}
    remaining = set(REVIEW) | {MUSHAF}
    for wid, checked, kept, groups, holds in scans:
        remaining.discard(wid)
        tally["checked"] += checked
        tally["preserved"] += kept
        if holds:
            held[wid] = [[surface,basis,ords] for (surface,basis),ords in holds.items()]
            tally["held"] += sum(len(v) for v in holds.values())
        if not groups:
            continue
        tally["changed_works"] += 1
        rows = patch["works"].setdefault(wid, [])
        for key, ordinals in groups.items():
            if key not in codes:
                codes[key] = len(patch["changes"])
                patch["changes"].append(dict(layer="L02.4", **dict(zip(
                    ("surface","before","after","form","origin","basis"), key))))
            rows.append([codes[key], ordinals])
            tally["changed"] += len(ordinals)
            tally[key[3]] += len(ordinals)
            tally[key[4]] += len(ordinals)
            if key[1] is None:
                tally["filled"] += len(ordinals)
    supplied = sum(len(ns) for _, reasons in REVIEW.values() for reason, ns in reasons.items()
                   if reason.startswith("emphatic "))
    l02.require(not remaining and tally["checked"] == 10127, "Incomplete pass")
    l02.require(tally["checked"] == tally["changed"]+tally["held"]+tally["preserved"]
                and tally["supplement"] == supplied and tally["filled"] == 0, "Inconsistent pass")
    for field in ("checked","changed","native","supplement","filled"):
        patch["totals"][field] += tally[field]
    patch["totals"]["changed_works"] = len(patch["works"])
    patch["totals"]["context"] += tally["changed"]
    patch.update(version=VERSION, parent_patch_sha256=PRIOR, lillah_totals=dict(tally),
                 lillah_held=held)
    return patch


def build(site, dest):
    folder = site / "analysis-v4-phase1"
    parent = (folder / "l02-v3.json").read_bytes()
    l02.require(l02.digest(parent) == PRIOR, "Unexpected prior patch")
    previous = json.loads(parent)["works"]
    cat = json.loads((site / "catalogue.json").read_bytes())
    published = json.loads((folder / "manifest.json").read_bytes())
    paired = json.loads((site / "candidates-v4-manifest.json").read_bytes())
    entries = published["works"]
    works = {w["id"]:w for w in cat["works"]}
    l02.require(cat["chunk_size"] == 32 and
                published["archive_sha256"] == paired["selected_release_sha256"] == l02.BASE_ZIP
                and published["engine_revision"] == paired["engine_revision"] == l02.REVISION
                and published["version"] == paired["version"] == l02.BASE
                and len(entries) == 333 and entries.keys() == paired["works"].keys(), "Release mismatch")
    jobs = [(site, works[wid], entry, paired["works"][wid],
             {n for _, ns in previous.get(wid,[]) for n in ns}) for wid,entry in entries.items()]
    with ProcessPoolExecutor(max_workers=4) as executor:
        patch = combine(parent, executor.map(scan, jobs))
    with dest.open("xb") as out:
        out.write(l02.encode(patch))
    print(VERSION, patch["lillah_totals"], patch["totals"], l02.digest(l02.encode(patch)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.site, args.output)
