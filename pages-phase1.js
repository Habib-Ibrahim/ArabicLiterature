"use strict";
(() => {
    const base = "./analysis-v4-phase1/";
    const cache = new Map();
    const version = "4.0-phase1+L02.24";
    const patchSHA = "e99a65341671e974b3d77e47e4395e73beffe6a7827eae7dc8e233a456ba304f";
    const priorSHA = "a3a39dfda2976c10237c6de8ee01c5607236e46f58014dc48a3a32d01a974b52";
    // Frozen forms for this edition. The full patch is also verified by digest.
    const tajri = {
        "تجرى|imperfect": ["جَرَى","جري","f3l01"],
        "تجرى|iv": ["أَجْرَى","جري","f3l04"],
        "تجرى|iv.passive": ["أُجْرِيَ","جري","f3l04pas"],
        "تجري|imperfect": ["جَرَى","جري","f3l01"],
        "تجري|iv": ["أَجْرَى","جري","f3l04"],
        "تجري|iv.passive": ["أُجْرِيَ","جري","f3l04pas"],
        "تجرين|iv": ["أَجْرَى","جري","f3l04"],
        "تجريه|iv": ["أَجْرَى@ه","جري@ه","f3l04@DMT"],
        "تجريها|iv": ["أَجْرَى@ها","جري@ها","f3l04@DMT"],
        "تجريهما|iv": ["أَجْرَى@هما","جري@هما","f3l04@DMT"],
        "تجريهن|iv": ["أَجْرَى@هن","جري@هن","f3l04@DMT"],
        "ستجري|imperfect": ["س@جَرَى","س@جري","SIN@f3l01"],
        "فتجرى|imperfect": ["ف@جَرَى","ف@جري","FA@f3l01"],
        "فتجرى|iv": ["ف@أَجْرَى","ف@جري","FA@f3l04"],
        "فتجري|imperfect": ["ف@جَرَى","ف@جري","FA@f3l01"],
        "فتجري|iv": ["ف@أَجْرَى","ف@جري","FA@f3l04"],
        "فتجريه|iv": ["ف@أَجْرَى@ه","ف@جري@ه","FA@f3l04@DMT"],
        "فتجريها|iv": ["ف@أَجْرَى@ها","ف@جري@ها","FA@f3l04@DMT"],
        "لتجري|emphatic": ["ل@جَرَى","ل@جري","lamz@f3l01"],
        "لتجري|emphatic.iv": ["ل@أَجْرَى","ل@جري","lamz@f3l04"],
        "لتجري|purpose": ["ل@جَرَى","ل@جري","hrfnsb@f3l01"],
        "وتجرى|imperfect": ["و@جَرَى","و@جري","WAW@f3l01"],
        "وتجرى|iv": ["و@أَجْرَى","و@جري","WAW@f3l04"],
        "وتجرى|iv.passive": ["و@أُجْرِيَ","و@جري","WAW@f3l04pas"],
        "وتجري|imperfect": ["و@جَرَى","و@جري","WAW@f3l01"],
        "وتجري|iv": ["و@أَجْرَى","و@جري","WAW@f3l04"],
        "وتجريه|iv": ["و@أَجْرَى@ه","و@جري@ه","WAW@f3l04@DMT"],
        "وتجريها|iv": ["و@أَجْرَى@ها","و@جري@ها","WAW@f3l04@DMT"],
        "وجرين|perfect": ["و@جَرَى","و@جري","WAW@f3l01"],
        "ولتجري|purpose": ["و@ل@جَرَى","و@ل@جري","WAW@hrfnsb@f3l01"],
    };
    const mushaf = "openiti_7aa5668ae4b76417864ba51f";
    const manHosts = {
        "man.relative": ["REL","مَنْ","من","ismwsl"],
        "man.conditional": ["COND","مَنْ","من","ismshrt"],
        "man.interrogative": ["INTG","مَنْ","من","ismstfh"],
        "manna.verb": ["V","مَنَّ","منن","f3l01"]
    };
    function manEvidence(delta, workId, n, rule) {
        const ids = workId === mushaf ? [n] : delta.man_verses[workId]?.[n];
        if (!ids?.length) throw Error("Missing L02.7 evidence");
        const rows = ids.map(id => delta.man_review[id]);
        const host = manHosts[rule.form];
        for (const row of rows) {
            if (!row || row[0] !== rule.surface || row[3] !== host[0] ||
                !/^\d+:\d+:\d+$/.test(row[1]) || !delta.man_reasons[row[4]])
                throw Error("Inconsistent L02.7 evidence");
        }
        const [, , comparison, role, reason, alternative] = rows[0];
        return {references:rows.map(row => row[1]), comparison, role, alternative,
                explanation:delta.man_reasons[reason], matched:workId !== mushaf};
    }
    const innaRules = {
        "إن|in.conditional": ["COND","native",["إِنْ","ان","hrfsrt"],[["إِنَّ","إنّ","hrfinna"],["إِنْ","ان","hrfjzm"]]],
        "إن|in.lightened": ["LIGHT","supplement",["إِنْ","إنّ","hrfinna"],[["إِنْ","ان","hrfsrt"],["إِنَّ","إنّ","hrfinna"]]],
        "إن|in.negative": ["NEG","supplement",["إِنْ","ان","hrfnaf"],[["إِنْ","ان","hrfsrt"],["إِنَّ","إنّ","hrfinna"]]],
        "إن|inna.heavy": ["ACC","native",["إِنَّ","إنّ","hrfinna"],[["إِنْ","ان","hrfsrt"]]],
        "فإن|in.conditional": ["COND","native",["ف@إِنْ","ف@ان","FA@hrfsrt"],[["ف@إِنَّ","ف@ان","FA@hrfinna"]]],
        "فإن|inna.heavy": ["ACC","native",["ف@إِنَّ","ف@ان","FA@hrfinna"],[["ف@إِنْ","ف@ان","FA@hrfsrt"]]],
        "وإن|in.conditional": ["COND","native",["و@إِنْ","و@ان","WAW@hrfsrt"],[["و@إِنَّ","و@إن","WAW@hrfinna"]]],
        "وإن|in.lightened": ["LIGHT","supplement",["و@إِنْ","و@إنّ","WAW@hrfinna"],[["و@إِن","و@إن","WAW@hrfsrt"],["و@إِنْ","و@ان","WAW@hrfsrt"]]],
        "وإن|in.negative": ["NEG","supplement",["و@إِنْ","و@ان","WAW@hrfnaf"],[["و@إِنَّ","و@إن","WAW@hrfinna"],["و@إِن","و@إن","WAW@hrfsrt"],["و@إِنْ","و@ان","WAW@hrfsrt"]]],
        "وإن|inna.heavy": ["ACC","native",["و@إِنَّ","و@إن","WAW@hrfinna"],[["و@إِن","و@إن","WAW@hrfsrt"],["و@إِنْ","و@ان","WAW@hrfsrt"]]],
    };
    function innaEvidence(delta, workId, n, rule) {
        const ids = workId === mushaf ? [n] : delta.inna_verses[workId]?.[n];
        if (!ids?.length) throw Error("Missing L02.8 evidence");
        const rows = ids.map(id => delta.inna_review[id]);
        const expected = innaRules[rule.surface+"|"+rule.form][0];
        for (const row of rows) {
            if (!row || row[0] !== rule.surface || row[3] !== expected ||
                !/^\d+:\d+:\d+$/.test(row[1]) || !delta.inna_reasons[row[4]])
                throw Error("Inconsistent L02.8 evidence");
        }
        const [, , comparison, role, reason, alternative] = rows[0];
        return {references:rows.map(row => row[1]), comparison, role, alternative,
                explanation:delta.inna_reasons[reason], matched:workId !== mushaf};
    }
    const laRules = {
        "فلا|la.prohibitive": ["PRO","supplement",["ف@لَا","ف@لا","FA@hrfjzm"],[["ف@لَا","ف@لا","FA@hrfnaf"]]],
        "لا|la.negative": ["NEG","native",["لَا","لا","hrfnaf"],[["لاَ","لا","hrfwsl"]]],
        "لا|la.prohibitive": ["PRO","supplement",["لَا","لا","hrfjzm"],[["لَا","لا","hrfnaf"]]],
        "ولا|la.prohibitive": ["PRO","supplement",["و@لَا","و@لا","WAW@hrfjzm"],[["و@لَا","و@لا","WAW@hrfnaf"]]],
    };
    function laEvidence(delta, workId, n, surface, roleExpected) {
        const ids = workId === mushaf ? [n] : delta.la_verses[workId]?.[n];
        if (!ids?.length) throw Error("Missing L02.9 evidence");
        const rows = ids.map(id => delta.la_review[id]);
        for (const row of rows) {
            if (!row || row[0] !== surface || (roleExpected && row[3] !== roleExpected) ||
                !["PRO","NEG","JINS","OATH"].includes(row[3]) ||
                !/^\d+:\d+:\d+$/.test(row[1]) || !delta.la_reasons[row[4]] ||
                JSON.stringify(row.slice(2)) !== JSON.stringify(rows[0].slice(2)))
                throw Error("Inconsistent L02.9 evidence");
        }
        const [, , comparison, role, reason, alternative] = rows[0];
        return {references:rows.map(row => row[1]), comparison, role, reason, alternative,
                explanation:delta.la_reasons[reason], matched:workId !== mushaf};
    }
    const idhRules = {
        "إذ|idh.time": ["IDH","supplement",["إِذْ","إذ","zrfzam"],[["إِذْ","إذ","hrftfsr"]]],
        "إذا|idha.sudden": ["SUR","native",["إِذَا","إذا","hrfmufj"],[["إِذَا","إذا","ismshrt"]]],
        "إذا|idha.time": ["TIME","supplement",["إِذَا","إذا","zrfzam"],[["إِذَا","إذا","ismshrt"]]],
        "إذا|idhan.response": ["ANS","native",["إِذًا","إذا","hrfjwb"],[["إِذَا","إذا","ismshrt"]]],
        "فإذا|idha.condition": ["COND","native",["ف@إِذَا","ف@إذا","FA@ismshrt"],[["ف@إِذًا","ف@إذا","FA@hrfjwb"]]],
        "فإذا|idha.sudden": ["SUR","native",["ف@إِذَا","ف@إذا","FA@hrfmufj"],[["ف@إِذًا","ف@إذا","FA@hrfjwb"],["ف@إِذَا","ف@إذا","FA@ismshrt"]]],
        "وإذ|idh.time": ["IDH","supplement",["و@إِذْ","و@إذ","WAW@zrfzam"],[["و@إِذْ","و@إذ","WAW@hrftfsr"]]],
        "وإذا|idha.condition": ["COND","native",["و@إِذَا","و@إذا","WAW@ismshrt"],[["و@إِذَا","و@إذا","WAW@hrfmufj"]]],
        "وإذا|idha.time": ["TIME","supplement",["و@إِذَا","و@إذا","WAW@zrfzam"],[["و@إِذَا","و@إذا","WAW@ismshrt"],["و@إِذَا","و@إذا","WAW@hrfmufj"]]],
        "وإذا|idhan.response": ["ANS","supplement",["و@إِذًا","و@إذا","WAW@hrfjwb"],[["و@إِذَا","و@إذا","WAW@hrfmufj"],["و@إِذَا","و@إذا","WAW@ismshrt"]]],
    };
    function idhEvidence(delta, workId, n, surface, roleExpected) {
        const ids = workId === mushaf ? [n] : delta.idh_verses[workId]?.[n];
        if (!ids?.length) throw Error("Missing L02.10 evidence");
        const rows = ids.map(id => delta.idh_review[id]);
        for (const row of rows) {
            if (!row || row[0] !== surface || (roleExpected && row[3] !== roleExpected) ||
                !["IDH","TIME","COND","SUR","ANS"].includes(row[3]) ||
                !/^\d+:\d+:\d+$/.test(row[1]) || !delta.idh_reasons[row[4]] ||
                JSON.stringify(row.slice(2)) !== JSON.stringify(rows[0].slice(2)))
                throw Error("Inconsistent L02.10 evidence");
        }
        const [, , comparison, role, reason, alternative] = rows[0];
        return {references:rows.map(row => row[1]), comparison, role, reason, alternative,
                explanation:delta.idh_reasons[reason], matched:workId !== mushaf};
    }
    const tenRules = {
        "أعلم|ten.AE": ["AE","native",["أَعْلَمُ","علم","adjcmpsup"],[["عَلَّمَ","علم","f3l02"]]],
        "أعلم|ten.AV": ["AV","native",["عَلِمَ","علم","f3l01"],[["عَلَّمَ","علم","f3l02"]]],
        "ألا|ten.AL": ["AL","supplement",["أَنْ@لَا","أنّ@لا","hrfinna@hrfnaf"],[["أَن@لَا","أن@لا","hrfnsb@hrfnaf"]]],
        "ألا|ten.AQ": ["AQ","native",["أَ@لَا","أ@لا","hrfstf@hrfnaf"],[["أَن@لَا","أن@لا","hrfnsb@hrfnaf"]]],
        "ألا|ten.AT": ["AT","native",["أَلَا","ألا","hrftnbh"],[["أَن@لَا","أن@لا","hrfnsb@hrfnaf"]]],
        "ألا|ten.PH": ["PH","supplement",["أَنْ@لَا","أن@لا","hrftfsr@hrfjzm"],[["أَن@لَا","أن@لا","hrfnsb@hrfnaf"]]],
        "أمة|ten.UM": ["UM","native",["أُمَّة","أمم","ismfemplutak"],[["أَمَة","أمو","ismfemplutak"]]],
        "أن|ten.AA": ["AA","native",["أَن","أن","hrfnsb"],[["أَنَّ","أنّ","hrfinna"]]],
        "أن|ten.AH": ["AH","native",["أَنَّ","أنّ","hrfinna"],[["أَن","أن","hrfnsb"]]],
        "أن|ten.AP": ["AP","supplement",["أَنْ","أن","hrfmas"],[["أَن","أن","hrfnsb"],["أَنَّ","أنّ","hrfinna"]]],
        "أن|ten.AZ": ["AZ","supplement",["أَنْ","أن","particle"],[["أَن","أن","hrfnsb"]]],
        "أن|ten.EX": ["EX","supplement",["أَنْ","أن","hrftfsr"],[["أَن","أن","hrfnsb"],["أَنَّ","أنّ","hrfinna"]]],
        "أن|ten.LI": ["LI","supplement",["أَنْ","أنّ","hrfinna"],[["أَنَّ","أنّ","hrfinna"],["أَن","أن","hrfnsb"]]],
        "بعد|ten.BD": ["BD","native",["بُعْد","بعد","ismmas1"],[["بَعْد","بعد","zrfzam"]]],
        "بعد|ten.BT": ["BT","native",["بَعْد","بعد","zrfzam"],[["بُعْد","بعد","ismmas1"]]],
        "فلما|ten.LT": ["LT","native",["ف@لَمَّا","ف@لمّا","FA@zrfzam"],[["فِلْم","فلم","ismfor"]]],
        "قبل|ten.QD": ["QD","supplement",["قِبَل","قبل","zrfmak"],[["قَبْل","قبل","zrfzam"]]],
        "قبل|ten.QF": ["QF","native",["قُبُل","قبل","ismori"],[["قَبَل","قبل","ismori"]]],
        "قبل|ten.QP": ["QP","native",["قِبَل","قبل","ismori"],[["قَبِلَ","قبل","f3l01"],["قَبْل","قبل","zrfzam"]]],
        "قبل|ten.QT": ["QT","native",["قَبْل","قبل","zrfzam"],[["قَبَل","قبل","ismori"]]],
        "قبلهم|ten.QH": ["QH","native",["قَبْل@هم","قبل@هم","zrfzam@DMT"],[["قَبَل@هم","قبل@هم","ismori@DMT"],["قَبِلَ@هم","قبل@هم","f3l01@DMT"]]],
        "لما|ten.LB": ["LB","supplement",["ل@مَا","ل@ما","lamibt@ismwsl"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
        "لما|ten.LD": ["LD","supplement",["ل@مَا","ل@ما","hrfgrr@hrfmas"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
        "لما|ten.LJ": ["LJ","native",["لَمَّا","لم","hrfjzm"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
        "لما|ten.LM": ["LM","supplement",["ل@مَا","ل@ما","hrfgrr@hrfmas"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
        "لما|ten.LP": ["LP","native",["ل@مَا","ل@ما","hrfgrr@ismwsl"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
        "لما|ten.LR": ["LR","supplement",["لَمَّا","لمّا","hrfexc"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
        "لما|ten.LT": ["LT","native",["لَمَّا","لمّا","zrfzam"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
        "لما|ten.LZ": ["LZ","supplement",["ل@مَا","ل@ما","lamz@ismwsl"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
        "لما|ten.VN": ["VN","supplement",["لَمّ","لمم","ismmas1"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
        "ما|ten.MM": ["MM","supplement",["مَا","ما","hrfmas"],[["مَا","ما","ismstfh"]]],
        "ما|ten.MR": ["MR","native",["مَا","ما","ismwsl"],[["مَا","ما","ismstfh"]]],
        "ولكن|ten.WK": ["WK","native",["و@لَكِنَّ","و@لكنّ","WAW@hrfinna"],[["و@لَكِنْ","و@لكن","WAW@hrfwsl"],["و@لَكَن","و@لكن","WAW@ismmas1"],["و@لَكَن","و@لكن","WAW@ismtak"]]],
        "ولكن|ten.WL": ["WL","native",["و@لَكِنْ","و@لكن","WAW@hrfwsl"],[["و@لَكَن","و@لكن","WAW@ismmas1"],["و@لَكَن","و@لكن","WAW@ismtak"]]],
        "ولما|ten.LJ": ["LJ","native",["و@لَمَّا","و@لم","WAW@hrfjzm"],[["أَوْلَمَ","ولم","f3l04"]]],
        "ولما|ten.LP": ["LP","native",["و@ل@مَا","و@ل@ما","WAW@hrfgrr@ismwsl"],[["أَوْلَمَ","ولم","f3l04"]]],
        "ولما|ten.LT": ["LT","native",["و@لَمَّا","و@لمّا","WAW@zrfzam"],[["أَوْلَمَ","ولم","f3l04"]]],
    };
    function tenEvidence(delta, workId, n, surface, roleExpected) {
        const ids = workId === mushaf ? [n] : delta.ten_verses[workId]?.[n];
        if (!ids?.length) throw Error("Missing L02.11 evidence");
        const rows = ids.map(id => delta.ten_review[id]);
        for (const row of rows) {
            if (!row || row[0] !== surface || (roleExpected && row[3] !== roleExpected) ||
                !delta.ten_labels[row[3]] || (row[5] && !delta.ten_labels[row[5]]) ||
                !/^\d+:\d+:\d+$/.test(row[1]) || !delta.ten_reasons[row[4]] ||
                JSON.stringify(row.slice(2)) !== JSON.stringify(rows[0].slice(2)))
                throw Error("Inconsistent L02.11 evidence");
        }
        const [, , comparison, role, reason, alternative] = rows[0];
        return {references:rows.map(row => row[1]), comparison, role, reason, alternative,
                label:delta.ten_labels[role], alternativeLabel:delta.ten_labels[alternative],
                explanation:delta.ten_reasons[reason], matched:workId !== mushaf};
    }
    const rankRules = {
        "أفلا|ranks.AFL": ["AFL","supplement",["أَ@ف@لَا","أ@ف@لا","hrfstf@FA@hrfnaf"],[["أَفَلَ","أفل","f3l01"],["أَفْل","أفل","ismmas1"]]],
        "أنزل|ranks.NZP": ["NZP","native",["أُنْزِلَ","نزل","f3l04pas"],[["أَنْزَلَ","نزل","f3l04"]]],
        "جاءهم|ranks.CAME": ["CAME","native",["جَاءَ@هم","جيأ@هم","f3l01@DMT"],[["جَاءٍ@هم","جيأ@هم","adj1act@DMT"]]],
        "علم|ranks.KN": ["KN","native",["عِلْم","علم","ismmas1"],[["عَلِمَ","علم","f3l01"]]],
        "علم|ranks.TEACH": ["TEACH","native",["عَلَّمَ","علم","f3l02"],[["عَلِمَ","علم","f3l01"]]],
        "على|ranks.PREP": ["PREP","native",["عَلَى","علو","hrfgrr"],[["عُلًى","علو","ismori"]]],
        "عند|ranks.IN_LOC": ["IN_LOC","native",["عِنْد","عند","zrfmak"],[["عِنْد","عند","zrfzam"],["عَنَد","عند","ismmas1"]]],
        "عند|ranks.IN_PRES": ["IN_PRES","native",["عِنْد","عند","zrfmak"],[["عِنْد","عند","zrfzam"],["عَنَد","عند","ismmas1"],["عَنَدَ","عند","f3l01"]]],
        "عند|ranks.IN_REL": ["IN_REL","native",["عِنْد","عند","zrfmak"],[["عِنْد","عند","zrfzam"],["عَنَد","عند","ismmas1"]]],
        "عند|ranks.IN_SRC": ["IN_SRC","native",["عِنْد","عند","zrfmak"],[["عَنَد","عند","ismmas1"]]],
        "كذبوا|ranks.K1P": ["K1P","native",["كُذِبَ","كذب","f3l01pas"],[["كَذَبَ","كذب","f3l01"]]],
        "كذبوا|ranks.K2A": ["K2A","native",["كَذَّبَ","كذب","f3l02"],[["كَذَبَ","كذب","f3l01"]]],
        "كذبوا|ranks.K2P": ["K2P","native",["كُذِّبَ","كذب","f3l02pas"],[["كَذَبَ","كذب","f3l01"]]],
        "لم|ranks.LAM": ["LAM","native",["لَمْ","لم","hrfjzm"],[["لِمَ","لم","ismstfh"]]],
        "لم|ranks.WHY": ["WHY","native",["لِمَ","لم","ismstfh"],[["لَم","لم","hrfjzm"]]],
        "واتقوا|ranks.WTI": ["WTI","native",["و@اِتَّقَى","و@وقي","WAW@f3l08"],[["و@تَاقَ","و@توق","WAW@f3l01"]]],
        "واتقوا|ranks.WTP": ["WTP","native",["و@اِتَّقَى","و@وقي","WAW@f3l08"],[["و@تَاقَ","و@توق","WAW@f3l01"]]],
        "يحب|ranks.LOVE": ["LOVE","native",["أَحَبَّ","حبب","f3l04"],[["حَبَا","حبو","f3l01"]]],
    };
    const batchRules = {
        "آمنا|batch.BELIEVE": ["BELIEVE","native",["آمَنَ","أمن","f3l04"],[["آمِن","أمن","adj1act"]]],
        "أوتوا|batch.GIVEN": ["GIVEN","native",["أُؤْتِيَ","أتي","f3l04pas"],[["أُتِيَ","أتي","f3l01pas"]]],
        "اتقوا|batch.GUARD_I": ["GUARD_I","native",["اِتَّقَى","وقي","f3l08"],[["تَاقَ","توق","f3l01"]]],
        "اتقوا|batch.GUARD_P": ["GUARD_P","native",["اِتَّقَى","وقي","f3l08"],[["تَاقَ","توق","f3l01"]]],
        "تكذبان|batch.DENY2": ["DENY2","native",["كَذَّبَ","كذب","f3l02"],[["كَذَبَ","كذب","f3l01"]]],
        "حق|batch.DUE": ["DUE","native",["حَقَّ","حقق","f3l01"],[["حَاقَ","حوق","f3l01"]]],
        "حق|batch.FULL": ["FULL","native",["حَقّ","حقق","ismtak"],[["حَاقَ","حوق","f3l01"]]],
        "حق|batch.RIGHT": ["RIGHT","native",["حَقّ","حقق","ismtak"],[["حَاقَ","حوق","f3l01"]]],
        "حق|batch.TRUE": ["TRUE","native",["حَقّ","حقق","ismtak"],[["حَاقَ","حوق","f3l01"]]],
        "قيل|batch.SAID": ["SAID","native",["قِيلَ","قول","f3l01pas"],[["قَالَ","قول","f3l01"]]],
        "لمن|batch.ASK": ["ASK","native",["ل@مَنْ","ل@من","hrfgrr@ismstfh"],[["ل@مَن","ل@من","hrfgrr@ismwsl"]]],
        "لمن|batch.LF_MIN": ["LF_MIN","supplement",["ل@مِنْ","ل@من","lamibt@hrfgrr"],[["ل@مَن","ل@من","hrfgrr@ismwsl"]]],
        "لمن|batch.LI_REL": ["LI_REL","supplement",["ل@مَنْ","ل@من","lamibt@ismwsl"],[["ل@مَن","ل@من","hrfgrr@ismwsl"]]],
        "لمن|batch.LZ_MIN": ["LZ_MIN","native",["ل@مِن","ل@من","lamz@hrfgrr"],[["ل@مَن","ل@من","hrfgrr@ismwsl"]]],
        "لمن|batch.LZ_REL": ["LZ_REL","supplement",["ل@مَنْ","ل@من","lamz@ismwsl"],[["ل@مَن","ل@من","hrfgrr@ismwsl"]]],
        "لمن|batch.OATH_C": ["OATH_C","supplement",["لَ@مَنْ","ل@من","particle@ismshrt"],[["ل@مَن","ل@من","hrfgrr@ismwsl"]]],
        "هدى|batch.GUIDANCE": ["GUIDANCE","native",["هُدًى","هدي","ismmas1"],[["هَدَى","هدي","f3l01"]]],
        "هدى|batch.GUIDED": ["GUIDED","native",["هَدَى","هدي","f3l01"],[["هُدًى","هدي","ismmas1"]]],
        "وعد|batch.PROMISE": ["PROMISE","native",["وَعْد","وعد","ismmas1"],[["وَعَدَ","وعد","f3l01"]]],
        "وعد|batch.PROMISED_A": ["PROMISED_A","native",["وَعَدَ","وعد","f3l01"],[["وَعْد","وعد","ismmas1"]]],
        "وعد|batch.PROMISED_P": ["PROMISED_P","native",["وُعِدَ","وعد","f3l01pas"],[["وَعَدَ","وعد","f3l01"]]],
        "يروا|batch.SEE_COND": ["SEE_COND","native",["رَأَى","رأي","f3l01"],[["رَأَى","رأي","f3l04"]]],
        "يروا|batch.SEE_NEG": ["SEE_NEG","native",["رَأَى","رأي","f3l01"],[["رَأَى","رأي","f3l04"]]],
        "يروا|batch.SEE_SUB": ["SEE_SUB","native",["رَأَى","رأي","f3l01"],[["رَأَى","رأي","f3l04"]]],
    };
    const jaaRules = {
        "jaa.ASKNA.24": ["أجئتنا",null,["أَ@جَاءَ@نا","أ@جيأ@نا","hrfstf@f3l01@DMT"],"supplement"],
        "jaa.BOTH.23": ["جئناهم",["جَوِيَ@نا@هم","جوي@نا@هم","f3l01@DMT@DMT"],["جَاءَ@هم","جيأ@هم","f3l01@DMT"],"supplement"],
        "jaa.BOTH.37": ["جئناك",null,["جَاءَ@ك","جيأ@ك","f3l01@DMT"],"supplement"],
        "jaa.BOTH.51": ["جئناكم",null,["جَاءَ@كم","جيأ@كم","f3l01@DMT"],"supplement"],
        "jaa.FEM.43": ["فجاءته",["فُجَاءَة@ه","فجأ@ه","ismmas1@DMT"],["ف@جَاءَ@ه","ف@جيأ@ه","FA@f3l01@DMT"],"native"],
        "jaa.LAMQ.44": ["لجاءهم",["ل@جَاءٍ@هم","ل@جيأ@هم","hrfgrr@adj1act@DMT"],["لَ@جَاءَ@هم","ل@جيأ@هم","particle@f3l01@DMT"],"supplement"],
        "jaa.OBJ.1": ["جاءكم",["جَاءٍ@كم","جيأ@كم","adj1act@DMT"],["جَاءَ@كم","جيأ@كم","f3l01@DMT"],"native"],
        "jaa.OBJ.11": ["وجاءهم",["و@جَاءٍ@هم","و@جيأ@هم","WAW@adj1act@DMT"],["و@جَاءَ@هم","و@جيأ@هم","WAW@f3l01@DMT"],"native"],
        "jaa.OBJ.22": ["فجاءها",["ف@جَاءٍ@ها","ف@جيأ@ها","FA@adj1act@DMT"],["ف@جَاءَ@ها","ف@جيأ@ها","FA@f3l01@DMT"],"native"],
        "jaa.OBJ.34": ["وجاءه",["و@جَاءٍ@ه","و@جيأ@ه","WAW@adj1act@DMT"],["و@جَاءَ@ه","و@جيأ@ه","WAW@f3l01@DMT"],"native"],
        "jaa.OBJ.35": ["وجاءك",["و@جَاءٍ@ك","و@جيأ@ك","WAW@adj1act@DMT"],["و@جَاءَ@ك","و@جيأ@ك","WAW@f3l01@DMT"],"native"],
        "jaa.OBJ.39": ["جاءني",["جَاءٍ@ني","جيأ@ني","adj1act@DMT"],["جَاءَ@ني","جيأ@ني","f3l01@DMT"],"native"],
        "jaa.OBJ.4": ["جاءك",["جَاءٍ@ك","جيأ@ك","adj1act@DMT"],["جَاءَ@ك","جيأ@ك","f3l01@DMT"],"native"],
        "jaa.OBJ.41": ["جاءها",["جَاءٍ@ها","جيأ@ها","adj1act@DMT"],["جَاءَ@ها","جيأ@ها","f3l01@DMT"],"native"],
        "jaa.OBJ.45": ["وجاءكم",["و@جَاءٍ@كم","و@جيأ@كم","WAW@adj1act@DMT"],["و@جَاءَ@كم","و@جيأ@كم","WAW@f3l01@DMT"],"native"],
        "jaa.ONA.18": ["جاءنا",["جَاءَ","جيأ","f3l01"],["جَاءَ@نا","جيأ@نا","f3l01@DMT"],"native"],
        "jaa.PASS.47": ["وجيء",["و@جَاءَ","و@جيء","WAW@f3l01"],["و@جِيءَ","و@جيأ","WAW@f3l01pas"],"native"],
        "jaa.READ.50": ["جاءنا",["جَاءٍ@نا","جيأ@نا","adj1act@DMT"],["جَاءَ@نا","جيأ@نا","f3l01@DMT"],"native"],
        "jaa.SUB.13": ["جئنا",["جَوِيَ@نا","جوي@نا","f3l01@DMT"],["جَاءَ","جيأ","f3l01"],"supplement"],
        "jaa.SUB.14": ["وجئنا",["و@جَوِيَ@نا","و@جوي@نا","WAW@f3l01@DMT"],["و@جَاءَ","و@جيأ","WAW@f3l01"],"supplement"],
        "jaa.T.32": ["جئتم",null,["جَاءَ","جيأ","f3l01"],"supplement"],
        "jaa.TMNA.20": ["جئتمونا",null,["جَاءَ@نا","جيأ@نا","f3l01@DMT"],"supplement"],
    };
    const kumRules = {
        "kum.0": ["جاءكم",["جَاءٍ@كم","جيأ@كم","adj1act@DMT"],["جَاءَ@كم","جيأ@كم","f3l01@DMT"],"native"],
        "kum.1": ["وجاءكم",["و@جَاءٍ@كم","و@جيأ@كم","WAW@adj1act@DMT"],["و@جَاءَ@كم","و@جيأ@كم","WAW@f3l01@DMT"],"native"],
        "kum.2": ["فجاءكم",["ف@جَاءٍ@كم","ف@جيأ@كم","FA@adj1act@DMT"],["ف@جَاءَ@كم","ف@جيأ@كم","FA@f3l01@DMT"],"native"],
    };
    const mushafRules = {
        "mu.0": ["اهدنا",["هَدَنَ","هدن","f3l01"],["هَدَى@نا","هدي@نا","f3l01@DMT"],"native"],
        "mu.1": ["المغضوب",["ال@مَغْضُوب","ال@غضب","ART@ismori"],["ال@مَغْضُوب","ال@غضب","ART@adj1pas"],"native"],
        "mu.10": ["وإنا",["و@إِنَّ","و@إنّ","WAW@hrfinna"],["و@إِنَّ@نا","و@إنّ@نا","WAW@hrfinna@DMT"],"supplement"],
        "mu.11": ["لعنهم",["ل@عَنْ@هم","ل@رضي@هم","hrfgrr@zrfusl@DMT"],["لَعَنَ@هم","لعن@هم","f3l01@DMT"],"native"],
        "mu.12": ["فلعنة",["ف@لُعْنَة","ف@لعن","FA@adjspl"],["ف@لَعْنَة","ف@لعن","FA@ismorf"],"native"],
        "mu.13": ["لفي",["أُلْفِيَ","لفو","f3l04pas"],["ل@فِي","ل@في","lamz@hrfgrr"],"supplement"],
        "mu.14": ["أولم",["أَوْلَمَ","ولم","f3l04"],["أَ@و@لَم","أ@و@لم","hrfstf@WAW@hrfjzm"],"supplement"],
        "mu.15": ["ذلكم",["أَذَالَ@كم","ذيل@كم","f3l04@DMT"],["ذَلِكَ","ذلك","ismdem"],"supplement"],
        "mu.16": ["اللهم",["ال@لَهِم","ال@لهم","ART@adjspl"],["اللَّه","أله","ismAll"],"supplement"],
        "mu.17": ["وإلى",["و@إِلًى","و@إلى","WAW@ismtak"],["و@إِلَى","و@إلى","WAW@hrfgrr"],"native"],
        "mu.18": ["لعنت",["ل@عَنَت","ل@عنت","hrfgrr@ismmas1"],["لَعْنَة","لعن","ismorf"],"supplement"],
        "mu.19": ["أفمن",null,["أَ@ف@مَنْ","أ@ف@من","hrfstf@FA@ismwsl"],"supplement"],
        "mu.2": ["ريب",["رِيبَ","روب","f3l01pas"],["رَيْب","ريب","ismmas1"],"native"],
        "mu.20": ["لفي",["أُلْفِيَ","لفو","f3l04pas"],["لَ@فِي","ل@في","particle@hrfgrr"],"supplement"],
        "mu.21": ["لعنا",["لَعْن","لعن","ismmas1"],["لَعَنَ","لعن","f3l01"],"native"],
        "mu.22": ["أمر",["أَمَرَ","أمر","f3l01"],["أَمْر","أمر","ismmas1"],"native"],
        "mu.23": ["ولعنه",["و@ل@عَنْ@ه","و@ل@رضي@ه","WAW@hrfgrr@zrfusl@DMT"],["و@لَعَنَ@ه","و@لعن@ه","WAW@f3l01@DMT"],"native"],
        "mu.24": ["أمر",["أَمْر","أمر","ismmas1"],["أَمَرَ","أمر","f3l01"],"native"],
        "mu.25": ["فإنا",["ف@إِنَّ","ف@إنّ","FA@hrfinna"],["ف@إِنَّ@نا","ف@إنّ@نا","FA@hrfinna@DMT"],"supplement"],
        "mu.26": ["لعنه",["لَعْن@ه","لعن@ه","ismmas1@DMT"],["لَعَنَ@ه","لعن@ه","f3l01@DMT"],"native"],
        "mu.27": ["ولعنوا",["و@لَعَنَ","و@لعن","WAW@f3l01"],["و@لُعِنَ","و@لعن","WAW@f3l01pas"],"native"],
        "mu.28": ["لعن",["لَعَنَ","لعن","f3l01"],["لُعِنَ","لعن","f3l01pas"],"native"],
        "mu.29": ["ينجيكم",["نَجّى@كم","نجو","f3l02@DMT"],["نَجَّى@كم","نجو@كم","f3l02@DMT"],"native"],
        "mu.3": ["ينفقون",["نَفَقَ","نفق","f3l01"],["أَنْفَقَ","نفق","f3l04"],"native"],
        "mu.30": ["لعنت",["لُعْنَة","لعن","adjspl"],["لَعَنَ","لعن","f3l01"],"native"],
        "mu.31": ["ولعنهم",["و@ل@عَنْ@هم","و@ل@رضي@هم","WAW@hrfgrr@zrfusl@DMT"],["و@لَعَنَ@هم","و@لعن@هم","WAW@f3l01@DMT"],"native"],
        "mu.32": ["أبت",["أَبَتَ","أبت","f3l01"],["أَب","أبو","ismtak"],"supplement"],
        "mu.33": ["لعنت",["لَعَنَ","لعن","f3l01"],["لَعْنَة","لعن","ismorf"],"supplement"],
        "mu.34": ["لعنوا",["لَعَنَ","لعن","f3l01"],["لُعِنَ","لعن","f3l01pas"],"native"],
        "mu.35": ["والعنهم",["و@ال@عَنْ@هم","و@ال@رضي@هم","WAW@ART@zrfusl@DMT"],["و@لَعَنَ@هم","و@لعن@هم","WAW@f3l01@DMT"],"native"],
        "mu.36": ["لعنا",["لاَعَ","لوع","f3l01"],["لَعْن","لعن","ismmas1"],"native"],
        "mu.37": ["لعنتي",["ل@عَنَت@ي","ل@عنت@ي","hrfgrr@ismmas1@DMT"],["لَعْنَة@ي","لعن@ي","ismorf@DMT"],"native"],
        "mu.38": ["وذلكم",["و@ذَلَّلَ@كم","و@ذلل@كم","WAW@f3l02@DMT"],["و@ذَلِكَ","و@ذلك","WAW@ismdem"],"supplement"],
        "mu.39": ["ولعنهم",["و@ل@عَنْ@هم","و@ل@رضي@هم","WAW@hrfgrr@zrfusl@DMT"],["و@لَعَنَ@هم","و@لعن@هم","WAW@f3l01@DMT"],"native"],
        "mu.4": ["يوقنون",["يُقِنَ","يقن","f3l01pas"],["أَيْقَنَ","يقن","f3l04"],"native"],
        "mu.40": ["كذلكم",["ك@ذَلّ@كم","ك@ذلل@كم","hrfgrr@ismmas1@DMT"],["ك@ذَلِكَ","ك@ذلك","hrfgrr@ismdem"],"supplement"],
        "mu.41": ["أفمن",null,["أَ@ف@مِنْ","أ@ف@من","hrfstf@FA@hrfgrr"],"supplement"],
        "mu.5": ["إلى",["إِلًى","إلى","ismtak"],["إِلَى","إلى","hrfgrr"],"native"],
        "mu.6": ["إنا",["إِنَّ","إنّ","hrfinna"],["إِنَّ@نا","إنّ@نا","hrfinna@DMT"],"supplement"],
        "mu.7": ["فهم",["فَهِمَ","فهم","f3l01"],["ف@هُوَ","ف@هو","FA@prnprs"],"native"],
        "mu.8": ["أيها",["أَيْ@ها","أي@ها","hrfcll@DMT"],["أَيُّهَا","أيّ","nida"],"native"],
        "mu.9": ["ذلكم",["ذَلَّلَ@كم","ذلل@كم","f3l02@DMT"],["ذَلِكَ","ذلك","ismdem"],"supplement"],
    };
    function edition24Evidence(delta, workId, n, role) {
        const row = delta.review24_refs[n], item = delta.review24_notes[role];
        if (workId !== mushaf || !row || !item || !/^\d+:\d+:\d+$/.test(row[0]))
            throw Error("Invalid L02.24 evidence");
        return {family:"edition24",role,label:item[0],comparison:row[1],verb:row[4],
                explanation:item[1]+(row[5] ? " Alternative · "+row[5]+"." : "")+(row[2] ? " MASAQ · "+row[2]+"." : ""),matched:false,references:[row[0]]};
    }
    function edition23Evidence(delta, workId, n, role) {
        const row = delta.review23_refs[n], item = delta.review23_notes[role];
        if (workId !== mushaf || !row || !item || !/^\d+:\d+:\d+$/.test(row[0]))
            throw Error("Invalid L02.23 evidence");
        return {family:"edition23",role,label:item[0],comparison:row[1],verb:row[4],
                explanation:item[1]+(row[5] ? " Alternative · "+row[5]+"." : "")+(row[2] ? " MASAQ · "+row[2]+"." : ""),matched:false,references:[row[0]]};
    }
    function edition22Evidence(delta, workId, n, role) {
        const row = delta.review22_refs[n], item = delta.review22_notes[role];
        if (workId !== mushaf || !row || !item || !/^\d+:\d+:\d+$/.test(row[0]))
            throw Error("Invalid L02.22 evidence");
        return {family:"edition22",role,label:item[0],comparison:row[1],verb:row[4],
                explanation:item[1]+(row[5] ? " Alternative · "+row[5]+"." : "")+(row[2] ? " MASAQ · "+row[2]+"." : ""),matched:false,references:[row[0]]};
    }
    function edition21Evidence(delta, workId, n, role) {
        const row = delta.review21_refs[n], item = delta.review21_notes[role];
        if (workId !== mushaf || !row || !item || !/^\d+:\d+:\d+$/.test(row[0]))
            throw Error("Invalid L02.21 evidence");
        return {family:"edition21",role,label:item[0],comparison:row[1],verb:row[4],
                explanation:item[1]+(row[5] ? " Alternative · "+row[5]+"." : "")+(row[2] ? " MASAQ · "+row[2]+"." : ""),matched:false,references:[row[0]]};
    }
    function edition20Evidence(delta, workId, n, role) {
        const row = delta.review20_refs[n], item = delta.review20_notes[role];
        if (workId !== mushaf || !row || !item || !/^\d+:\d+:\d+$/.test(row[0]))
            throw Error("Invalid L02.20 evidence");
        return {family:"edition20",role,label:item[0],comparison:row[1],verb:row[4],
                explanation:item[1]+(row[2] ? " MASAQ · "+row[2]+"." : ""),matched:false,references:[row[0]]};
    }
    function edition19Evidence(delta, workId, n, role) {
        const row = delta.review19_refs[n], item = delta.review19_notes[role];
        if (workId !== mushaf || !row || !item || !/^\d+:\d+:\d+$/.test(row[0]))
            throw Error("Invalid L02.19 evidence");
        return {family:"edition19",role,label:item[0],comparison:row[1],verb:row[4],
                explanation:item[1]+(row[2] ? " MASAQ · "+row[2]+"." : ""),matched:false,references:[row[0]]};
    }
    function editionEvidence(delta, workId, n, role) {
        const row = delta.review18_refs[n], item = delta.review18_notes[role];
        if (workId !== mushaf || !row || !item || !/^\d+:\d+:\d+$/.test(row[0]))
            throw Error("Invalid L02.18 evidence");
        return {family:"edition18",role,label:item[0],comparison:row[1],verb:row[4],
                explanation:item[1]+(row[2] ? " MASAQ · "+row[2]+"." : ""),matched:false,references:[row[0]]};
    }
    function dualEvidence(delta, workId, n, role) {
        const row = delta.dual_refs[n], item = delta.dual_notes[role];
        if (workId !== mushaf || !row || !item || !/^\d+:\d+:\d+$/.test(row[0]))
            throw Error("Invalid L02.17 evidence");
        return {family:"dual",role,label:item[0],comparison:row[1],verb:row[6],
                explanation:item[1] + (row[2] ? " MASAQ · " + row[2] + "." : ""),
                matched:false,references:[row[0]]};
    }
    function muEvidence(delta, workId, n, role) {
        const row = delta.mu_refs[n];
        if (workId !== mushaf || !row || !delta.mu_labels[role] ||
            !delta.mu_reasons[role] || !/^\d+:\d+:\d+$/.test(row[0]))
            throw Error("Unexpected L02.16 evidence");
        return {family:"mushaf",role,label:delta.mu_labels[role],comparison:row[1],
                explanation:delta.mu_reasons[role], matched:false, references:[row[0]]};
    }
    function kumEvidence(delta, workId, n, surface) {
        const row = delta.kum_evidence[workId]?.[n];
        const excerpt = Array.isArray(row);
        const reason = excerpt ? "excerpt" : row;
        const refs = excerpt ? row[1].map(id => delta.jaa_review[id]) : [];
        if (workId === mushaf || !Object.hasOwn(delta.kum_reasons,reason) ||
            excerpt && (!Number.isInteger(row[0]) || row[0] < 5 || !refs.length ||
            refs.some(r => !r || r[0] !== surface || r[2] !== "V" || r[3] !== "OBJ")))
            throw Error("Unexpected L02.15 evidence");
        return {family:"jaa",role:"OBJ",label:delta.jaa_labels.OBJ,reason,
                explanation:delta.kum_reasons[reason], matched:false,
                shared:excerpt ? row[0] : 0, references:refs.map(r => r[1])};
    }
    function jaaEvidence(delta, workId, n, surface, role) {
        const evidence = reviewedEvidence(delta,"jaa","L02.14",workId,n,surface,role);
        if (evidence.comparison !== "V") throw Error("Unexpected L02.14 evidence");
        return {...evidence,family:"jaa"};
    }
    function reviewedEvidence(delta, group, layer, workId, n, surface, roleExpected) {
        const ids = workId === mushaf ? [n] : delta[group + "_verses"][workId]?.[n];
        if (!ids?.length) throw Error("Missing " + layer + " evidence");
        const rows = ids.map(id => delta[group + "_review"][id]);
        for (const row of rows) {
            if (!row || row[0] !== surface || (roleExpected && row[3] !== roleExpected) ||
                !delta[group + "_labels"][row[3]] || (row[5] && !delta[group + "_labels"][row[5]]) ||
                !/^\d+:\d+:\d+$/.test(row[1]) || !delta[group + "_reasons"][row[4]] ||
                JSON.stringify(row.slice(2)) !== JSON.stringify(rows[0].slice(2)))
                throw Error("Inconsistent " + layer + " evidence");
        }
        const [, , comparison, role, reason, alternative] = rows[0];
        return {references:rows.map(row => row[1]), comparison, role, reason, alternative,
                label:delta[group + "_labels"][role], alternativeLabel:delta[group + "_labels"][alternative],
                explanation:delta[group + "_reasons"][reason], matched:workId !== mushaf};
    }
    let manifestPromise, patchPromise;
    const checked = async response => {
        if (!response.ok) throw Error("AAW2 v4 release file unavailable");
        return response;
    };
    function manifest() {
        if (!manifestPromise) {
            manifestPromise = fetch(base + "manifest.json?v=l02-24").then(checked).then(r => r.json()).then(m => {
                if (m.schema !== "aaw2-selected-context-manifest-v1" ||
                    m.version !== "4.0-phase1" || m.work_count !== 333 ||
                    m.token_count !== 28346234 || m.annotated_tokens !== 27850112 ||
                    m.effective_version !== version || m.selection_patch?.sha256 !== patchSHA ||
                    m.selection_patch.file !== "l02-v24.json.gz" ||
                    !m.works || Object.keys(m.works).length !== m.work_count)
                    throw Error("Unexpected AAW2 v4 release manifest");
                return m;
            }).catch(err => { manifestPromise = undefined; throw err; });
        }
        return manifestPromise;
    }
    const lexical = t => t === null ? null : {lemma:t[0],root:t[1],pos:t[2]};
    function patch(m) {
        if (!patchPromise) patchPromise = (async () => {
            const response = await checked(await fetch(base + m.selection_patch.file));
            const packed = await response.arrayBuffer();
            const stream = new Blob([packed]).stream().pipeThrough(new DecompressionStream("gzip"));
            const bytes = await new Response(stream).arrayBuffer();
            const sum = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
                b => b.toString(16).padStart(2,"0")).join("");
            if (sum !== patchSHA) throw Error("AAW2 L02 checksum mismatch");
            const d = JSON.parse(new TextDecoder().decode(bytes));
            if (d.schema !== "arabicliterature-selected-delta-v1" || d.version !== version ||
                d.parent_patch_sha256 !== priorSHA || d.base_archive_sha256 !== m.archive_sha256 || d.base_version !== m.version ||
                d.engine_revision !== m.engine_revision || d.token_count !== m.token_count ||
                d.totals.changed !== m.selection_patch.changed_tokens ||
                Object.keys(d.works).length !== m.selection_patch.changed_works)
                throw Error("AAW2 L02 release mismatch");
            return d;
        })().catch(error => { patchPromise = undefined; throw error; });
        return patchPromise;
    }
    function overlay(work, entry, m) {
        if (cache.has(work.id)) return cache.get(work.id);
        if (cache.size >= 2) cache.delete(cache.keys().next().value);
        const pending = (async () => {
            if (!/^openiti_[a-f0-9]+$/.test(work.id) ||
                entry.file !== work.id + ".json.gz" ||
                entry.source_sha256 !== work.source_sha256 ||
                entry.token_count !== work.token_count)
                throw Error("AAW2 v4 annotation source differs from text");
            const response = await checked(await fetch(base + entry.file));
            const bytes = new Uint8Array(await response.arrayBuffer());
            const sha = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
                b => b.toString(16).padStart(2,"0")).join("");
            if (sha !== entry.sha256) throw Error("AAW2 v4 annotation checksum mismatch");
            const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
            const data = await new Response(stream).json();
            if (data.schema !== "aaw2-selected-context-v1" ||
                data.work_id !== work.id || data.source_sha256 !== work.source_sha256 ||
                data.token_count !== work.token_count ||
                !Array.isArray(data.selected) || data.selected.length !== work.token_count ||
                !Array.isArray(data.analysis_table) || JSON.stringify(data.fields) !== '["lemma","root","pos"]')
                throw Error("AAW2 v4 annotation format or alignment mismatch");
            const delta = await patch(m);
            const edits = new Map();
            for (const [index, ordinals] of delta.works[work.id] || []) {
                const rule = delta.changes[index];
                if (!rule) throw Error("Missing selection change");
                if (rule.layer === "L02.17" || rule.layer === "L02.18" || rule.layer === "L02.19" || rule.layer === "L02.20" || rule.layer === "L02.21" || rule.layer === "L02.22" || rule.layer === "L02.23" || rule.layer === "L02.24") {
                    if (work.id !== mushaf || rule.after.length !== 3 ||
                        new Set(rule.after.map(item=>item.split("@").length)).size !== 1 ||
                        !["native","supplement"].includes(rule.origin)) throw Error("Invalid L02.17 selection");
                } else if (rule.layer === "L02.16") {
                    const expected = mushafRules[rule.form];
                    if (work.id !== mushaf || !expected || JSON.stringify(expected) !== JSON.stringify(
                        [rule.surface,rule.before,rule.after,rule.origin]))
                        throw Error("Invalid L02.16 selection");
                } else if (rule.layer === "L02.15") {
                    const expected = kumRules[rule.form];
                    if (!expected || JSON.stringify(expected) !== JSON.stringify(
                        [rule.surface,rule.before,rule.after,rule.origin]))
                        throw Error("Invalid L02.15 selection");
                } else if (rule.layer === "L02.14") {
                    const expected = jaaRules[rule.form];
                    if (!expected || JSON.stringify(expected) !== JSON.stringify(
                        [rule.surface,rule.before,rule.after,rule.origin]))
                        throw Error("Invalid L02.14 selection");
                } else if (rule.layer === "L02.13") {
                    const item = batchRules[rule.surface+"|"+rule.form];
                    if (!item || rule.origin !== item[1] || JSON.stringify(rule.after) !== JSON.stringify(item[2]) ||
                        !item[3].some(before => JSON.stringify(rule.before) === JSON.stringify(before)))
                        throw Error("Invalid L02.13 selection");
                } else if (rule.layer === "L02.12") {
                    const item = rankRules[rule.surface+"|"+rule.form];
                    if (!item || rule.origin !== item[1] || JSON.stringify(rule.after) !== JSON.stringify(item[2]) ||
                        !item[3].some(before => JSON.stringify(rule.before) === JSON.stringify(before)))
                        throw Error("Invalid L02.12 selection");
                } else if (rule.layer === "L02.11") {
                    const item = tenRules[rule.surface+"|"+rule.form];
                    if (!item || rule.origin !== item[1] || JSON.stringify(rule.after) !== JSON.stringify(item[2]) ||
                        !item[3].some(before => JSON.stringify(rule.before) === JSON.stringify(before)))
                        throw Error("Invalid L02.11 selection");
                } else if (rule.layer === "L02.10") {
                    const item = idhRules[rule.surface+"|"+rule.form];
                    if (!item || rule.origin !== item[1] || JSON.stringify(rule.after) !== JSON.stringify(item[2]) ||
                        !item[3].some(before => JSON.stringify(rule.before) === JSON.stringify(before)))
                        throw Error("Invalid L02.10 selection");
                } else if (rule.layer === "L02.9") {
                    const item = laRules[rule.surface+"|"+rule.form];
                    if (rule.form === "la.negative" &&
                        (work.id !== mushaf || ordinals.length !== 1 || ordinals[0] !== 35263))
                        throw Error("Unexpected L02.9 conjunction correction");
                    if (!item || rule.origin !== item[1] || JSON.stringify(rule.after) !== JSON.stringify(item[2]) ||
                        !item[3].some(before => JSON.stringify(rule.before) === JSON.stringify(before)))
                        throw Error("Invalid L02.9 selection");
                } else if (rule.layer === "L02.8") {
                    const item = innaRules[rule.surface+"|"+rule.form];
                    if (!item || rule.origin !== item[1] || JSON.stringify(rule.after) !== JSON.stringify(item[2]) ||
                        !item[3].some(before => JSON.stringify(rule.before) === JSON.stringify(before)))
                        throw Error("Invalid L02.8 selection");
                } else if (rule.layer === "L02.7") {
                    const lead = {"من":["","",""], "ومن":["و@","و@","WAW@"], "فمن":["ف@","ف@","FA@"]}[rule.surface];
                    const host = manHosts[rule.form];
                    if (!lead || !host || rule.origin !== "native" ||
                        JSON.stringify(rule.after) !== JSON.stringify(lead.map((prefix,i) => prefix+host[i+1])))
                        throw Error("Invalid L02.7 selection");
                    const prep = ["مِن","مِنْ"].some(lemma => JSON.stringify(rule.before) ===
                        JSON.stringify([lead[0]+lemma, lead[1]+"من", lead[2]+"hrfgrr"]));
                    if (!prep && !(work.id === mushaf && rule.surface === "من" &&
                        rule.form === "man.interrogative" && ordinals.length === 1 && ordinals[0] === 48638 &&
                        JSON.stringify(rule.before) === JSON.stringify(["مَنْ","من","ismwsl"])))
                        throw Error("Invalid L02.7 prior");
                } else if (rule.layer === "L02.6") {
                    const expected = tajri[rule.surface + "|" + rule.form];
                    const added = ["purpose","emphatic","emphatic.iv"].includes(rule.form);
                    if (!expected || JSON.stringify(expected) !== JSON.stringify(rule.after) ||
                        rule.origin !== (added ? "supplement" : "native"))
                        throw Error("Invalid L02.6 selection");
                } else if (rule.layer === "L02.5") {
                    const lead = {
                        "الحق":["",""], "فالحق":["ف@","FA@"], "والحق":["و@","WAW@"],
                        "بالحق":["ب@","hrfgrr@"], "وبالحق":["و@ب@","WAW@hrfgrr@"],
                        "للحق":["ل@","hrfgrr@"], "وللحق":["و@ل@","WAW@hrfgrr@"],
                        "كالحق":["ك@","hrfgrr@"]
                    }[rule.surface];
                    const host = {
                        "haqq.noun":["ال@حَقّ","ال@حقق","ART@ismtak"],
                        "haqq.adjective":["ال@حَقّ","ال@حقق","ART@adjspl"],
                        "haqq.emphatic":["ال@حَقّ","ال@حقق","ART@ismtak"],
                        "lahiqa":["لَحِقَ","لحق","f3l01"], "alhaqa":["أَلْحَقَ","لحق","f3l04"],
                        "huqq":["ال@حُقّ","ال@حقق","ART@ismori"]
                    }[rule.form];
                    const emphatic = rule.form === "haqq.emphatic";
                    const verb = rule.form === "lahiqa" || rule.form === "alhaqa";
                    if (!lead || !host || (verb && lead[1].includes("hrfgrr")) ||
                        (rule.form === "haqq.adjective" && rule.surface !== "الحق") ||
                        (emphatic && rule.surface !== "للحق") ||
                        rule.origin !== (emphatic ? "supplement" : "native") ||
                        JSON.stringify(rule.after) !== JSON.stringify([
                            lead[0]+host[0], lead[0]+host[1], (emphatic ? "lamz@" : lead[1])+host[2]
                        ])) throw Error("Invalid L02.5 selection");
                } else if (rule.layer === "L02.4") {
                    const lead = {"لله":["",""], "فلله":["ف@","FA@"], "ولله":["و@","WAW@"]}[rule.surface];
                    const emphatic = rule.form === "lillah.emphatic";
                    const lam = emphatic ? "lamibt" : "hrfgrr";
                    if (!lead || (!emphatic && rule.form !== "lillah.prep") ||
                        rule.origin !== (emphatic ? "supplement" : "native") ||
                        JSON.stringify(rule.after) !== JSON.stringify([
                            lead[0]+"ل@اللَّه", lead[0]+"ل@أله", lead[1]+lam+"@ismAll"
                        ])) throw Error("Invalid L02.4 selection");
                } else if (rule.layer === "L02.3") {
                    const words = rule.after[0].split("@"), roots = rule.after[1].split("@");
                    const tags = rule.after[2].split("@");
                    const expected = {
                        "kull":["كُلّ","كلل","ismori"], "kall.burden":["كَلّ","كلل","ismmas1"],
                        "kalla.particle":["كَلاَّ","كلا","hrfrd3"], "akala.imperative":["أَكَلَ","أكل","f3l01"],
                        "wukkila.verb":["وُكِّلَ","وكل","f3l02pas"], "wakkala.verb":["وَكَّلَ","وكل","f3l02"]
                    }[rule.form];
                    const at = expected ? words.indexOf(expected[0]) : -1;
                    if (at < 0 || words.length !== tags.length || words.length !== roots.length ||
                        roots[at] !== expected[1] || tags[at] !== expected[2] ||
                        (tags.at(-1) === "DMT" && !rule.surface.endsWith(words.at(-1))))
                        throw Error("Invalid L02.3 selection");
                } else if (rule.layer === "L02.2") {
                    const words = rule.after[0].split("@"), tags = rule.after[2].split("@");
                    const isParticle = rule.form === "rubb.particle";
                    const at = words.indexOf(isParticle ? "رُبَّ" : "رَبّ");
                    if ((!isParticle && rule.form !== "rabb.noun") || at < 0 ||
                        rule.after[1].split("@")[at] !== "ربب" ||
                        tags[at] !== (isParticle ? "hrfgrr" : "ismtak"))
                        throw Error("Invalid L02.2 selection");
                } else if (rule.layer || (rule.form === "dhu.gen"
                    ? rule.surface !== "لذي" || rule.after[2] !== "hrfgrr@ismorm" || rule.before[2] !== "ismwsl"
                    : rule.after[2].split("@").at(-1) !== "ismwsl"))
                    throw Error("Invalid L02 reading");
                for (const n of ordinals) {
                    const code = data.selected[n-1];
                    const before = code === -1 ? null : data.analysis_table[code];
                    if (!Number.isSafeInteger(n) || n < 1 || n > data.token_count || edits.has(n) ||
                        JSON.stringify(rule.before) !== JSON.stringify(before))
                        throw Error("L02 prior reading mismatch");
                    const evidence = rule.layer === "L02.24"
                        ? edition24Evidence(delta,work.id,n,rule.form) :
                        rule.layer === "L02.23"
                        ? edition23Evidence(delta,work.id,n,rule.form) :
                        rule.layer === "L02.22"
                        ? edition22Evidence(delta,work.id,n,rule.form) :
                        rule.layer === "L02.21"
                        ? edition21Evidence(delta,work.id,n,rule.form) :
                        rule.layer === "L02.20"
                        ? edition20Evidence(delta,work.id,n,rule.form) :
                        rule.layer === "L02.19"
                        ? edition19Evidence(delta,work.id,n,rule.form) :
                        rule.layer === "L02.18"
                        ? editionEvidence(delta,work.id,n,rule.form) :
                        rule.layer === "L02.17"
                        ? dualEvidence(delta,work.id,n,rule.form) :
                        rule.layer === "L02.16"
                        ? muEvidence(delta,work.id,n,rule.form) :
                        rule.layer === "L02.15"
                        ? kumEvidence(delta,work.id,n,rule.surface) :
                        rule.layer === "L02.14"
                        ? jaaEvidence(delta,work.id,n,rule.surface,rule.form.split(".")[1]) :
                        rule.layer === "L02.13"
                        ? reviewedEvidence(delta,"batch","L02.13",work.id,n,rule.surface,batchRules[rule.surface+"|"+rule.form][0]) :
                        rule.layer === "L02.12"
                        ? reviewedEvidence(delta,"ranks","L02.12",work.id,n,rule.surface,rankRules[rule.surface+"|"+rule.form][0]) :
                        rule.layer === "L02.11"
                        ? tenEvidence(delta,work.id,n,rule.surface,tenRules[rule.surface+"|"+rule.form][0]) :
                        rule.layer === "L02.10"
                        ? idhEvidence(delta,work.id,n,rule.surface,idhRules[rule.surface+"|"+rule.form][0]) :
                        rule.layer === "L02.9"
                        ? laEvidence(delta,work.id,n,rule.surface,laRules[rule.surface+"|"+rule.form][0]) :
                        rule.layer === "L02.8" ? innaEvidence(delta,work.id,n,rule) :
                        rule.layer === "L02.7" ? manEvidence(delta,work.id,n,rule) : null;
                    edits.set(n, evidence ? {...rule, evidence} : rule);
                }
            }
            const held = new Map();
            for (const [id, review] of [["L02.5",delta.haqq_held],["L02.6",delta.tajri_held]]) {
                for (const [surface,reason,ordinals] of review[work.id] || []) {
                    for (const n of ordinals) {
                        if (!Number.isSafeInteger(n) || n < 1 || n > data.token_count ||
                            edits.has(n) || held.has(n)) throw Error("Invalid " + id + " review position");
                        held.set(n,{id,surface,reason});
                    }
                }
            }
            // Preserve a contextual gloss for every checked, unchanged negative.
            const contexts = new Map();
            const source = work.id === mushaf;
            const positions = source ? delta.la_review : delta.la_verses[work.id];
            for (const [k, match] of Object.entries(positions || {})) {
                const n = Number(k);
                if (!Number.isSafeInteger(n) || n < 1 || n > data.token_count || held.has(n))
                    throw Error("Invalid L02.9 position");
                if (edits.has(n)) {
                    if (edits.get(n).layer !== "L02.9") throw Error("Overlapping L02.9 position");
                    continue;
                }
                const surface = (source ? match : delta.la_review[match[0]])[0];
                const evidence = laEvidence(delta,work.id,n,surface);
                const expected = {"لا":["لَا","لا","hrfnaf"],"ولا":["و@لَا","و@لا","WAW@hrfnaf"],
                                  "فلا":["ف@لَا","ف@لا","FA@hrfnaf"]}[surface];
                if (!expected || evidence.role === "PRO" ||
                    JSON.stringify(data.analysis_table[data.selected[n-1]]) !== JSON.stringify(expected))
                    throw Error("Unexpected retained L02.9 reading");
                contexts.set(n,{id:"L02.9",surface,evidence,sha256:"1c7e6be8954946e6ad8b5f974d6a408e30b9c8289e185e288bdd2cfa9cc99622"});
            }
            const occasions = source ? delta.idh_review : delta.idh_verses[work.id];
            for (const [k, match] of Object.entries(occasions || {})) {
                const n = Number(k);
                if (!Number.isSafeInteger(n) || n < 1 || n > data.token_count || held.has(n) || contexts.has(n))
                    throw Error("Invalid L02.10 position");
                if (edits.has(n)) {
                    if (edits.get(n).layer !== "L02.10") throw Error("Overlapping L02.10 position");
                    continue;
                }
                const surface = (source ? match : delta.idh_review[match[0]])[0];
                const evidence = idhEvidence(delta,work.id,n,surface);
                const expected = evidence.role === "COND" ?
                    {"إذا":["إِذَا","إذا","ismshrt"],"وإذا":["و@إِذَا","و@إذا","WAW@ismshrt"],
                     "فإذا":["ف@إِذَا","ف@إذا","FA@ismshrt"]}[surface] :
                    evidence.role === "ANS" && surface === "فإذا" ? ["ف@إِذًا","ف@إذا","FA@hrfjwb"] : null;
                if (!expected || JSON.stringify(data.analysis_table[data.selected[n-1]]) !== JSON.stringify(expected))
                    throw Error("Unexpected retained L02.10 reading");
                contexts.set(n,{id:"L02.10",surface,evidence,sha256:"2aecf311601fc3e32a62911b49d2e7f4a0d526927776f22bf01dbcb9a266c28b"});
            }
            const aligned = source ? delta.ten_review : delta.ten_verses[work.id];
            for (const [k, match] of Object.entries(aligned || {})) {
                const n = Number(k);
                if (!Number.isSafeInteger(n) || n < 1 || n > data.token_count || held.has(n) || contexts.has(n))
                    throw Error("Invalid L02.11 position");
                if (edits.has(n)) {
                    if (edits.get(n).layer !== "L02.11") throw Error("Overlapping L02.11 position");
                    continue;
                }
                const surface = (source ? match : delta.ten_review[match[0]])[0];
                const evidence = tenEvidence(delta,work.id,n,surface);
                const expected = delta.ten_retained[surface+"|"+evidence.role];
                const selected = data.analysis_table[data.selected[n-1]];
                if (!expected?.some(t => JSON.stringify(t) === JSON.stringify(selected)))
                    throw Error("Unexpected retained L02.11 reading");
                contexts.set(n,{id:"L02.11",surface,evidence,sha256:"5fc7f371ac5c21dbbda0f135c06447ea65a82f3054a050665318aa781a4cc153"});
            }
            for (const [group, layer, sha256] of [["ranks","L02.12","6b16f3755684c3678126da046eeb7584d4bce830dd28b1a2b865d374b0084e41"],["batch","L02.13","cfdd693cac2729410b7a24d2f76db4c566c6c3ff27e5c7cbdb22b94a161b0728"]]) {
                const review = delta[group + "_review"];
                const positions = source ? review : delta[group + "_verses"][work.id];
                for (const [k, match] of Object.entries(positions || {})) {
                    const n = Number(k);
                    if (!Number.isSafeInteger(n) || n < 1 || n > data.token_count || held.has(n) || contexts.has(n))
                        throw Error("Invalid " + layer + " position");
                    if (edits.has(n)) {
                        if (edits.get(n).layer !== layer) throw Error("Overlapping " + layer + " position");
                        continue;
                    }
                    const surface = (source ? match : review[match[0]])[0];
                    const evidence = reviewedEvidence(delta,group,layer,work.id,n,surface);
                    const expected = delta[group + "_retained"][surface+"|"+evidence.role];
                    const selected = data.analysis_table[data.selected[n-1]];
                    if (!expected?.some(t => JSON.stringify(t) === JSON.stringify(selected)))
                        throw Error("Unexpected retained " + layer + " reading");
                    contexts.set(n,{id:layer,surface,evidence,sha256});
                }
            }
            {
                const prior = new Set(delta.jaa_protected);
                const positions = source ? delta.jaa_review : delta.jaa_verses[work.id];
                for (const [k, hit] of Object.entries(positions || {})) {
                    const n = Number(k);
                    const ref = source ? n : hit[0];
                    const [surface,,,role] = delta.jaa_review[ref];
                    if (!Number.isSafeInteger(n) || n < 1 || n > data.token_count)
                        throw Error("Invalid L02.14 position");
                    if (edits.has(n)) {
                        if (edits.get(n).layer !== (prior.has(ref) ? "L02.12" : "L02.14") ||
                            edits.get(n).surface !== surface) throw Error("Unexpected prior جاء reading");
                        continue;
                    }
                    const expected = delta.jaa_retained[ref];
                    if (!expected || held.has(n) || contexts.has(n) || prior.has(ref) ||
                        JSON.stringify(data.analysis_table[data.selected[n-1]]) !== JSON.stringify(expected))
                        throw Error("Unexpected retained L02.14 reading");
                    const evidence = jaaEvidence(delta,work.id,n,surface,role);
                    contexts.set(n,{id:"L02.14",surface,evidence,sha256:"a5118d67e3efbbac4de1dad219d836558459cb94221266485dc2ba53fa8f815d"});
                }
            }
            if (source) for (const [k, [surface,ref,category,reading]] of Object.entries(delta.mu_open)) {
                const n = Number(k);
                if (!Number.isSafeInteger(n) || n < 1 || n > data.token_count ||
                    held.has(n) || edits.has(n) || contexts.has(n)) throw Error("L02.16 overlap");
                held.set(n,{id:"L02.16",surface,reason:category,reading,ref,ordinal:n});
            }
            if (source) for (const [key,x] of Object.entries(delta.review24_unchanged)) {
                const n=Number(key), previous=contexts.get(n);
                if (edits.has(n) || held.has(n) || (previous && !(previous.id==="L02.9" && x.rule==="Rebut")) ||
                    JSON.stringify(data.analysis_table[data.selected[n-1]])!==JSON.stringify(x.before))
                    throw Error("Unexpected L02.24 context at "+n);
                const evidence=edition24Evidence(delta,work.id,n,x.rule);
                const span=x.status==="Span" ? delta.lexical_spans[0] : null;
                if (span && (span.work_id!==work.id || span.ref!==evidence.references[0] ||
                    span.surfaces[span.ordinals.indexOf(n)]!==x.surface)) throw Error("Invalid L02.24 span");
                contexts.set(n,{id:"L02.24",surface:x.surface,evidence,sha256:patchSHA,previous,span});
            }
            return {data, edits, held, contexts};
        })().catch(error => { cache.delete(work.id); throw error; });
        cache.set(work.id,pending);
        return pending;
    }
    async function read(work, token) {
        const m = await manifest();
        const entry = Object.prototype.hasOwnProperty.call(m.works,work.id) ? m.works[work.id] : null;
        if (!entry) return {state:"not_in_phase1", version:m.version};
        const prefix = work.id + ".w";
        const ordinal = Number(token.id.slice(prefix.length));
        if (!token.id.startsWith(prefix) || !Number.isSafeInteger(ordinal) ||
            ordinal < 1 || ordinal > entry.token_count)
            throw Error("Invalid AAW2 v4 token ID");
        const {data, edits, held, contexts} = await overlay(work,entry,m);
        const change = edits.get(ordinal);
        if (change) {
            if (token.surface !== undefined && change.surface !== token.surface)
                throw Error("L02 token surface mismatch");
            const {before,after,origin,form,basis} = change;
            return {state:"selected",version,reading:lexical(after),
                    patch:{id:change.layer || "L02.1",origin,form,basis,
                           sha256:change.layer === "L02.24" ? patchSHA :
                               change.layer === "L02.23" ? priorSHA :
                               change.layer === "L02.22" ? "bf252fa20d39478cbe9c6b22898ad2fb97d50c06171f6172c3d306164e7af4a3" :
                               change.layer === "L02.21" ? "17255dc741668ce283ee728a3c98dd925d1c3251d1aa21cfe59b1ec3aaadb6ff" :
                               change.layer === "L02.20" ? "fa84ab33b807e0ed55f88f5c0b66a9befdb4f0db310d34419c2fb8cb08c2287b" :
                               change.layer === "L02.19" ? "0b2c0e2501b48b7ee81d909b93f2db84774c5f72357a7283dbd6ce08dbd7efdf" :
                               change.layer === "L02.18" ? "55e85a201f6152972570d1e960c2ae182bc92951c6cc11c2760a19308284b4d2" :
                               change.layer === "L02.17" ? "643a2cd428c7250c9daf5a44f71ee815ea8caf4db41d4b1e73713585c617e20a" :
                               change.layer === "L02.16" ? "40561897dba605fe141d75bbf0750e61a11c2f9e250e258b4862b77d4e6d49a0" :
                               change.layer === "L02.15" ? "519c47fe960033fee3dad53b0ca061422cfe79418bb7c7e809a680939d820f9c" :
                               change.layer === "L02.14" ? "a5118d67e3efbbac4de1dad219d836558459cb94221266485dc2ba53fa8f815d" :
                               change.layer === "L02.13" ? "cfdd693cac2729410b7a24d2f76db4c566c6c3ff27e5c7cbdb22b94a161b0728" :
                               change.layer === "L02.12" ? "6b16f3755684c3678126da046eeb7584d4bce830dd28b1a2b865d374b0084e41" :
                               change.layer === "L02.11" ? "5fc7f371ac5c21dbbda0f135c06447ea65a82f3054a050665318aa781a4cc153" :
                               change.layer === "L02.10" ? "2aecf311601fc3e32a62911b49d2e7f4a0d526927776f22bf01dbcb9a266c28b" :
                               change.layer === "L02.9" ? "1c7e6be8954946e6ad8b5f974d6a408e30b9c8289e185e288bdd2cfa9cc99622" :
                               change.layer === "L02.8" ? "237a9dea200a550a43fcfb54f3d32f62cf9a15a77d984dacb1cbb38daca62c4c" :
                               change.layer === "L02.7" ? "043ee8000b488fb048f852815d50e8b4fe2b8a3dd1dae651a0c8e54386173d1b" :
                               change.layer === "L02.6" ? "c6408d1ebe22a404b21525e19876d2c9ab0bea2b0db6ba4634ab70d8ec326d85" :
                               change.layer === "L02.5" ? "c1737411f2fa6b701269b4da27c0a6fca37bce2579042ef0c3f1887ca60ac6c7" :
                               change.layer === "L02.4" ? "9ed27864aee0c9f35b53eaecf80c501be4f2ee4e1aa74c19843ebd30ad663b4a" :
                               change.layer === "L02.3" ? "e29bda4330c23861ee7b4796904c5c3e512b22d7280975ae124757ffb19c9cb3" :
                               change.layer === "L02.2" ? "34dc2e0cec3ed536473afe4f87a23e21b184efb7f9bb202cd7b2a0873253b23c" : "636c12ed5a07ce142acd19382ac3fe8008869f613372012b2d1818d2e2974fdc",
                           original:lexical(before), ...(change.evidence ? {evidence:change.evidence} : {})}};
        }
        const code = data.selected[ordinal-1];
        if (code === -1) {
            const review = held.get(ordinal);
            if (review && token.surface !== undefined && review.surface !== token.surface)
                throw Error("L02 review surface mismatch");
            return {state:"unresolved",version,...(review ? {review} : {})};
        }
        if (!Number.isSafeInteger(code) || code < 0 || code >= data.analysis_table.length)
            throw Error("Invalid AAW2 v4 reading code");
        const triple = data.analysis_table[code];
        if (!Array.isArray(triple) || triple.length !== 3 ||
            triple.some(x => x !== null && typeof x !== "string"))
            throw Error("Invalid AAW2 v4 reading");
        const [lemma,root,pos] = triple;
        const review = held.get(ordinal);
        if (review && token.surface !== undefined && review.surface !== token.surface)
            throw Error("L02 review surface mismatch");
        const classification = contexts.get(ordinal);
        if (classification && token.surface !== undefined && classification.surface !== token.surface)
            throw Error("L02 classification surface mismatch");
        return {state:"selected",version,reading:{lemma,root,pos},
                ...(review ? {review} : {}), ...(classification ? {classification} : {})};
    }
    window.aawPhase1 = {read};
})();
