"use strict";
(() => {
    const labels = {"INL":"حروف مقطّعة","adjcmpsup":"اسم تفضيل","hrfrd3":"حرف ردع","noun":"اسم","verb":"فعل","adjective":"صفة","particle":"حرف أو أداة","ART":"\"ال\" التعريف","DMT":"الضمائر المتصلة (ضمير متصل)","FA":"الفاء (وظائف متعدّدة)","MA":"(ما)","SIN":"سين الاستقبال (سَـ)","WAW":"الواو (وظائف متعدّدة)","adj10act":"اسم فاعل من الصيغة العاشرة (مُسْتَفْعِلٌ)","adj10pas":"اسم مفعول من الصيغة العاشرة (مُسْتَفْعَلٌ)","adj1act":"اسم فاعل من الصيغة الأولى (فَاعِلٌ)","adj1pas":"اسم مفعول من الصيغة الأولى (مَفْعُولٌ)","adj2act":"اسم فاعل من الصيغة الثانية (مُفَعِّلٌ)","adj2pas":"اسم مفعول من الصيغة الثانية (مُفَعَّلٌ)","adj3act":"اسم فاعل من الصيغة الثالثة (مُفَاعِلٌ)","adj3pas":"اسم مفعول من الصيغة الثالثة (مُفَاعَلٌ)","adj4act":"اسم فاعل من الصيغة الرابعة (مُفْعِلٌ)","adj4pas":"اسم مفعول من الصيغة الرابعة (مُفْعَلٌ)","adj4rad1act":"اسم فاعل (من مجرّد رباعي) (مُتَرْجِم)","adj4rad1pas":"اسم مفعول (من مجرّد رباعيّ) (مُتَرْجَم)","adj4rad2act":"اسم فاعل (من مزيد رباعي) (مُتَتَرْجِم)","adj4rad4act":"اسم فاعل (من مزيد رباعي) (مُقْشَعِرّ)","adj5act":"اسم فاعل من الصيغة الخامسة (مُتَفَعِّلٌ)","adj5pas":"اسم مفعول من الصيغة الخامسة (مُتَفَعَّلٌ)","adj6act":"اسم فاعل من الصيغة السادسة (مُتَفَاعِلٌ)","adj6pas":"اسم مفعول من الصيغة السادسة (مُتَفَاعَلٌ)","adj7act":"اسم فاعل من الصيغة السابعة (مُنْفَعِلٌ)","adj7pas":"اسم مفعول من الصيغة السابعة (مُنْفَعَلٌ)","adj8act":"اسم فاعل من الصيغة الثامنة (مُفْتَعِلٌ)","adj8pas":"اسم مفعول من الصيغة الثامنة (مُفْتَعَلٌ)","adjaf3al":"صفة وزن (أفعل)","adjaf3alfa3la2":"صفة وزن (أفعل/فعلاء)","adjfa33al":"صفة وزن (فعّال)","adjfa3al":"صفة وزن (فَعَل)","adjfa3el":"صفة وزن (فَعِل)","adjfa3l":"صفة وزن (فَعْل)","adjfa3lan":"صفة وزن (فَعلان)","adjfa3ol":"صفة وزن (فَعُل)","adjfa3oul":"صفة وزن (فَعول)","adjfaiil":"صفة وزن (فَعيل)","adjfe33il":"صفة وزن (فِعّيل)","adjfo3l":"صفة وزن (فُعْل)","adjmef3al":"صفة وزن (مِفعال)","adjnis":"نسبة) (كِتَابِيّ، شَمْسِيّ...)","adjspl":"حال...","dmm":"الضمائر المنفصلة (النصب) (إياه-إياك)","f3l01":"مجرّد على وزن \"فعل\" (فَعلَ)","f3l02":"مزيد على وزن \"فعّل\" (فَعَّلَ)","f3l03":"مزيد على وزن \"فاعل\" (فَاعَلَ)","f3l04":"مزيد على وزن \"أفعَل\" (اَفْعَلَ)","f3l05":"مزيد على وزن \"تفعّل\" (تَفَعَّلَ)","f3l06":"مزيد على وزن \"تفاعل\" (تَفَاعَلَ)","f3l07":"مزيد على وزن \"انفعل\" (اِنْفَعَلَ)","f3l08":"مزيد على وزن \"افتعل\" (اِفْتَعَلَ)","f3l09":"مزيد على وزن \"افعلّ\" (اِفْعَلَّ)","f3l10":"مزيد على وزن \"استفعل\" (اِسْتَفْعَلَ)","f3l11":"مزيد على وزن \"اِفْعالّ\" (اِفْعَالَّ)","f3l12":"مزيد على وزن \"افعوعل\" (اِفْعَوْعَلَ)","f3l13":"مزيد على وزن \"افْعَوَّلَ\" (اِفْعَوَّلَ)","f3l4rad1":"مجرّد رباعيّ على وزن \"فعلَلَ\" (تَرْجَمَ)","f3l4rad2":"مزيد رباعيّ على وزن \"تفعلَلَ\" (تَقَهْقَرَ)","f3l4rad4":"مزيد رباعي على وزن \"افْعَلَلّ\" (اِطمَأَنَّ)","f3l4rad5":"افعَلَلْ إرعوى","f3lirr":"فعل جامد","hrf3ard":"حرف عرض","hrfcll":"حرف نداء","hrfexc":"أداة استثناء","hrfgrr":"حرف جرّ","hrfinna":"الأحرف المشبّهة بالفعل","hrfjwb":"حرف جواب (نعم)","hrfjzm":"أداة جزم","hrfmas":"حرف مصدري","hrfmufj":"إذا الفجائيّة","hrfnaf":"حرف نفي","hrfnsb":"أداة نصب","hrfsrt":"حرف شرط","hrfstf":"حرف استفهام","hrfstqb":"حرف استقبال","hrfta7kik":"حرف تحقيق","hrftfsl":"أداة تفصيل","hrftfsr":"حرف تفسير","hrftnbh":"حرف تنبيه","hrftswiya":"همزة التسوية","hrftwq3":"حرف تقليل","hrfwsl":"حرف عطف","inmnsb":"اسم علم أو نسبة (الْخُرَاسَانِيّ)","ism4mas":"مصدر من الوزن \"أفعل\" (إِفْعَالٌ)","ism4mas1":"مصدر من الوزن \"فعلل\" (تَرْجَمَة)","ism4mas2":"مصدر من الوزن \"تفعلل\" (تَكَرْدُس)","ism4mas4":"مزيد رباعي على وزن \"افْعَلَلّ\" (اِطمَأَنَّ)","ismAll":"أسماء حسنى","ismcit":"اسم مدينة","ismdem":"اسم إشارة","ismexc":"اسم استثناء","ismf3l":"اسم فعل","ismfemplutak":"اسم مؤنّث (جمعه تكسير)","ismfempluunk":"اسم مؤنث (لا جمع له)","ismfor":"أسماء أعجميّة","ismhayw":"اسم حيوان","ismjm3":"اسم جمع","ismlqb":"اسم علم (لقب) (الْمَأْمُون)","ismma5":"مصدر من الوزن \"تفعّل\" (تَفَعُّلٌ)","ismmas1":"مصدر من الوزن \"فعل\"","ismmas10":"مصدر من الوزن \"استفعل\" (اِسْتِفْعَالٌ)","ismmas2":"مصدر من الوزن \"فعّل\" (تَفْعِيلٌ)","ismmas3":"مصدر من الوزن \"فاعل\" (مُفَاعَلَةٌ، فِعَالٌ)","ismmas4":"مصدر من الوزن \"أفعل\" (إِفْعَالٌ)","ismmas5":"مصدر من الوزن \"تفعّل\" (تَفَعُّلٌ)","ismmas6":"مصدر من الوزن \"تفاعل\" (تَفَاعُلٌ)","ismmas7":"مصدر من الوزن \"انفعل\" (اِنْفِعَال)","ismmas8":"مصدر من الوزن \"افتعل\" (اِفْتِعَال)","ismmas9":"مصدر من الوزن \"افعلّ\" (اِفْعِلاَلٌ)","ismmorm":"اسم مذكّر (جمعه مذكر سالم)","ismmplf":"اسم مذكّر (جمعه مؤنّث سالم)","ismmth":"أسماء الأشهر","ismnbt":"اسم نبات","ismnsb":"اسم علم أو نسبة (الْخُرَاسَانِيّ)","ismnty":"اسم وحدة (زَجْرَة)","ismorf":"اسم مؤنّث (جمعه مؤنّث سالم)","ismori":"اسم مذكّر (لا جمع له)","ismorm":"اسم مذكّر (جمعه مذكر سالم)","ismprs":"اسم علم","ismreg":"اسم دولة","ismshrt":"اسم شرط","ismstfh":"اسم استفهام","ismtak":"اسم مذكّر (جمعه تكسير)","ismtrb":"اسم شعب","ismwsl":"اسم موصول","kamkhab":"كم خبريّة","lamamr":"لام الأمر","lamibt":"لام ابتداء","lamz":"اللام المزحلقة","nida":"نداء","nountwk":"نون توكيد","prnprs":"ضمير منفصل (الرفع) (أَنَا، أَنْتَ، هُوَ ...)","rmqcard":"عدد أصلي (أَحَدٌ، إِثْنَانِ، ثَلاَثَةٌ...)","rqmcard":"عدد أصلي (أَحَدٌ، إِثْنَانِ، ثَلاَثَةٌ...)","rqmord":"عدد ترتيبي (أَوَّلٌ، ثَانٍ، ثَالِثٌ...)","talkhis":"اختصار","zrfmak":"ظروف مكان","zrfzam":"ظروف زمان","f3l01pas":"مجرّد على وزن \"فعل\" (فَعلَ) (رمز المبني للمجهول)","f3l02pas":"مزيد على وزن \"فعّل\" (فَعَّلَ) (رمز المبني للمجهول)","f3l03pas":"مزيد على وزن \"فاعل\" (فَاعَلَ) (رمز المبني للمجهول)","f3l04pas":"مزيد على وزن \"أفعَل\" (اَفْعَلَ) (رمز المبني للمجهول)","f3l05pas":"مزيد على وزن \"تفعّل\" (تَفَعَّلَ) (رمز المبني للمجهول)","f3l06pas":"مزيد على وزن \"تفاعل\" (تَفَاعَلَ) (رمز المبني للمجهول)","f3l07pas":"مزيد على وزن \"انفعل\" (اِنْفَعَلَ) (رمز المبني للمجهول)","f3l08pas":"مزيد على وزن \"افتعل\" (اِفْتَعَلَ) (رمز المبني للمجهول)","f3l09pas":"مزيد على وزن \"افعلّ\" (اِفْعَلَّ) (رمز المبني للمجهول)","f3l10pas":"مزيد على وزن \"استفعل\" (اِسْتَفْعَلَ) (رمز المبني للمجهول)","f3l11pas":"مزيد على وزن \"اِفْعالّ\" (اِفْعَالَّ) (رمز المبني للمجهول)","f3l12pas":"مزيد على وزن \"افعوعل\" (اِفْعَوْعَلَ) (رمز المبني للمجهول)","f3l13pas":"مزيد على وزن \"افْعَوَّلَ\" (اِفْعَوَّلَ) (رمز المبني للمجهول)","f3l4rad1pas":"مجرّد رباعيّ على وزن \"فعلَلَ\" (تَرْجَمَ) (رمز المبني للمجهول)","f3l4rad2pas":"مزيد رباعيّ على وزن \"تفعلَلَ\" (تَقَهْقَرَ) (رمز المبني للمجهول)","f3l4rad4pas":"مزيد رباعي على وزن \"افْعَلَلّ\" (اِطمَأَنَّ) (رمز المبني للمجهول)","f3l4rad5pas":"افعَلَلْ إرعوى (رمز المبني للمجهول)","f3lirrpas":"فعل جامد (رمز المبني للمجهول)"};
    const lexical = new Set(["adjcmpsup","adj10act","adj10pas","adj1act","adj1pas","adj2act","adj2pas","adj3act","adj3pas","adj4act","adj4pas","adj4rad1act","adj4rad1pas","adj4rad2act","adj4rad4act","adj5act","adj5pas","adj6act","adj6pas","adj7act","adj7pas","adj8act","adj8pas","adjaf3al","adjaf3alfa3la2","adjective","adjfa33al","adjfa3al","adjfa3el","adjfa3l","adjfa3lan","adjfa3ol","adjfa3oul","adjfaiil","adjfe33il","adjfo3l","adjmef3al","adjnis","adjspl","dmm","f3l01","f3l01pas","f3l02","f3l02pas","f3l03","f3l03pas","f3l04","f3l04pas","f3l05","f3l05pas","f3l06","f3l06pas","f3l07","f3l07pas","f3l08","f3l08pas","f3l09","f3l09pas","f3l10","f3l10pas","f3l11","f3l11pas","f3l12","f3l12pas","f3l13","f3l13pas","f3l4rad1","f3l4rad1pas","f3l4rad2","f3l4rad2pas","f3l4rad4","f3l4rad4pas","f3l4rad5","f3l4rad5pas","f3lirr","f3lirrpas","inmnsb","ism4mas","ism4mas1","ism4mas2","ism4mas4","ismAll","ismcit","ismdem","ismexc","ismf3l","ismfemplutak","ismfempluunk","ismfor","ismhayw","ismjm3","ismlqb","ismma5","ismmas1","ismmas10","ismmas2","ismmas3","ismmas4","ismmas5","ismmas6","ismmas7","ismmas8","ismmas9","ismmorm","ismmplf","ismmth","ismnbt","ismnsb","ismnty","ismorf","ismori","ismorm","ismprs","ismreg","ismshrt","ismstfh","ismtak","ismtrb","ismwsl","kamkhab","noun","prnprs","rmqcard","rqmcard","rqmord","talkhis","verb","zrfmak","zrfzam"]);
    const clitics = new Set(["ART","DMT","FA","SIN","WAW","hrfcll","hrfgrr","lamamr","lamibt","lamz","nida","nountwk"]);
    function mainSegment(lemmas, roots, tags, evidence = null) {
        // Treat a particle as the host only for the exact combinations below.
        if (tags.length === lemmas.length && tags.length === roots.length) {
            if (evidence?.family === "edition24") {
                const i=tags.includes("f3lirr") ? tags.indexOf("f3lirr") : tags.findLastIndex(t=>t!=="DMT");
                if (i>=0) return {lemma:lemmas[i],root:roots[i],pos:tags[i]};
            }
            if (["edition22", "edition23"].includes(evidence?.family)) {
                const i = tags.findLastIndex(t => !["DMT","particle","nountwk"].includes(t));
                if (i>=0) return {lemma:lemmas[i],root:roots[i],pos:tags[i]};
                if (tags.length===1) return {lemma:lemmas[0],root:roots[0],pos:tags[0]};
            }
            if (evidence?.family === "edition21") {
                const host = {Kullama:"ismori",AsIf:"hrfinna",Restrict:"hrfinna",AnyTerm:"ismshrt",Because:"hrfgrr"}[evidence.role];
                const i = host ? tags.indexOf(host) : tags.length-1;
                if (i>=0) return {lemma:lemmas[i],root:roots[i],pos:tags[i]};
            }
            if (evidence?.family === "edition20") {
                const host = {Extra:"hrfsrt",Condition:"hrfsrt",Praise:"f3lirr",Block:"hrfinna",
                              Rub:"hrfgrr",LightAn:"hrfinna"}[evidence.role];
                const i = host ? tags.indexOf(host) : tags.findLastIndex(t => !["DMT","nountwk"].includes(t));
                if (i>=0) return {lemma:lemmas[i],root:roots[i],pos:tags[i]};
            }
            if (evidence?.family === "edition18" || evidence?.family === "edition19") {
                const i = evidence.role === "MaLam" ? tags.indexOf("ismstfh") :
                    evidence.role === "Kullama" ? tags.indexOf("ismori") :
                    tags.findLastIndex(t => !["DMT","nountwk"].includes(t));
                if (i>=0) return {lemma:lemmas[i],root:roots[i],pos:tags[i]};
            }
            if (evidence?.family === "dual") {
                const i = tags.findLastIndex(t => !["DMT","nountwk"].includes(t));
                if (i >= 0) return {lemma:lemmas[i],root:roots[i],pos:tags[i]};
            }
            const triple = [lemmas.join("@"), roots.join("@"), tags.join("@")].join("|");
            if (evidence?.family === "mushaf") {
                // In these reviewed readings, the particle or pronoun is the head.
                const host = {
                    "إِنَّ@نا|إنّ@نا|hrfinna@DMT":0,
                    "و@إِنَّ@نا|و@إنّ@نا|WAW@hrfinna@DMT":1,
                    "ف@إِنَّ@نا|ف@إنّ@نا|FA@hrfinna@DMT":1,
                    "ل@فِي|ل@في|lamz@hrfgrr":1,
                    "لَ@فِي|ل@في|particle@hrfgrr":1,
                    "و@إِلَى|و@إلى|WAW@hrfgrr":1,
                    "أَ@و@لَم|أ@و@لم|hrfstf@WAW@hrfjzm":2,
                    "أَ@ف@مَنْ|أ@ف@من|hrfstf@FA@ismwsl":2,
                    "أَ@ف@مِنْ|أ@ف@من|hrfstf@FA@hrfgrr":2
                }[triple];
                if (Number.isInteger(host)) return {lemma:lemmas[host],root:roots[host],pos:tags[host]};
            }
            const came = lemmas.indexOf("جَاءَ");
            if (came > 0 && ["جيأ","جيء"].includes(roots[came]) && tags[came] === "f3l01" &&
                tags.slice(0,came).every(t => ["hrfstf","particle","WAW","FA"].includes(t)))
                return {lemma:lemmas[came], root:roots[came], pos:tags[came]};
            if (["ل@مِن|ل@من|lamz@hrfgrr", "ل@مِنْ|ل@من|lamibt@hrfgrr",
                 "لَ@مَنْ|ل@من|particle@ismshrt"].includes(triple))
                return {lemma:lemmas[1], root:roots[1], pos:tags[1]};
            if (triple === "أَ@ف@لَا|أ@ف@لا|hrfstf@FA@hrfnaf")
                return {lemma:lemmas[2], root:roots[2], pos:tags[2]};
            if (["و@لَكِنَّ|و@لكنّ|WAW@hrfinna", "و@لَكِنْ|و@لكن|WAW@hrfwsl",
                 "و@لَمَّا|و@لم|WAW@hrfjzm", "ل@مَا|ل@ما|hrfgrr@hrfmas",
                 "أَ@لَا|أ@لا|hrfstf@hrfnaf"].includes(triple))
                return {lemma:lemmas[1], root:roots[1], pos:tags[1]};
            if (["أَنْ@لَا|أنّ@لا|hrfinna@hrfnaf", "أَنْ@لَا|أن@لا|hrftfsr@hrfjzm",
                 "أَن@لَا|أن@لا|hrfnsb@hrfnaf"].includes(triple))
                return {lemma:lemmas[0], root:roots[0], pos:tags[0]};
        }
        // The response and surprise particles can be hosts after waw or fa.
        if (tags.length === 2 && lemmas.length === 2 && roots.length === 2 &&
            roots[0] === lemmas[0] && ((tags[0] === "WAW" && lemmas[0] === "و") ||
                                      (tags[0] === "FA" && lemmas[0] === "ف")) &&
            roots[1] === "إذا" && ((lemmas[1] === "إِذَا" && tags[1] === "hrfmufj") ||
                                  (lemmas[1] === "إِذًا" && tags[1] === "hrfjwb")))
            return {lemma:lemmas[1], root:roots[1], pos:tags[1]};
        // Only a matching waw or fa can precede this independent particle.
        if (tags.length === 2 && lemmas.length === 2 && roots.length === 2 &&
            roots[0] === lemmas[0] && ((tags[0] === "WAW" && lemmas[0] === "و") ||
                                      (tags[0] === "FA" && lemmas[0] === "ف")) &&
            lemmas[1] === "لَا" && roots[1] === "لا" && ["hrfjzm","hrfnaf"].includes(tags[1]))
            return {lemma:lemmas[1], root:roots[1], pos:tags[1]};
        // Keep the particle as the host in the attested وَإِن and فَإِن readings.
        if (tags.length === 2 && lemmas.length === 2 && roots.length === 2 &&
            roots[0] === lemmas[0] && ((tags[0] === "WAW" && lemmas[0] === "و") ||
                                      (tags[0] === "FA" && lemmas[0] === "ف")) &&
            ((tags[1] === "hrfinna" && ((lemmas[1] === "إِنْ" && roots[1] === "إنّ") ||
              (lemmas[1] === "إِنَّ" && ["ان","إن","إنّ"].includes(roots[1])))) ||
             (["hrfnaf","hrfsrt"].includes(tags[1]) && lemmas[1] === "إِنْ" && roots[1] === "ان") ||
             (tags[1] === "hrfsrt" && lemmas[1] === "إِن" && ["ان","إن"].includes(roots[1]))))
            return {lemma:lemmas[1], root:roots[1], pos:tags[1]};
        if (lemmas.length !== tags.length || lemmas.some(piece => !piece) ||
            tags.some((code, index) => !lexical.has(code) && !clitics.has(code) &&
                !(code === "hrfnsb" && lemmas[index] === "ل" &&
                  lemmas[index+1] === "جَرَى" && tags[index+1] === "f3l01") &&
                !(index === 0 && code === "hrfstf" && lemmas[index] === "أَ" &&
                  lemmas.includes("رَبّ")))) return null;
        // In وَمِنْ and فَمِنْ, the preposition itself is the host.
        if (tags.length === 2 && roots.length === 2 && tags[1] === "hrfgrr" &&
            ["مِن","مِنْ"].includes(lemmas[1]) && roots[1] === "من" &&
            roots[0] === lemmas[0] && ((tags[0] === "WAW" && lemmas[0] === "و") ||
                                      (tags[0] === "FA" && lemmas[0] === "ف")))
            return {lemma:lemmas[1], root:roots[1], pos:tags[1]};
        const hosts = tags.map((tag, index) =>
            lexical.has(tag) || (tag === "hrfgrr" && lemmas[index] === "رُبَّ" && roots[index] === "ربب")
                ? index : -1).filter(index => index >= 0);
        if (hosts.length !== 1) return null;
        const [index] = hosts;
        return {lemma: lemmas[index], root: roots.length === tags.length ? roots[index] || null : null, pos: tags[index]};
    }

    function describe(value) {
        if (typeof value !== "string" || !value.trim()) return [];
        return value.split("@").map(code => ({
            code,
            arabic: Object.hasOwn(labels, code) ? labels[code] : null,
        }));
    }
    function append(parent, value, gloss = null) {
        describe(value).forEach(({code, arabic}, index) => {
            if (index) parent.append(" + ");
            const meaning = document.createElement("bdi");
            meaning.lang = "ar";
            meaning.dir = "rtl";
            meaning.textContent = gloss || arabic || "رمز غير مفسر";
            const raw = document.createElement("bdi");
            raw.dir = "ltr";
            raw.textContent = code;
            parent.append(meaning, " (", raw, ")");
        });
    }
    function appendReading(parent, {lemma, root, pos, category}, evidence = null) {
        const parts = value => typeof value === "string" && value ? value.split("@") : [];
        const lemmas = parts(lemma), roots = parts(root), tags = parts(pos);
        // The native adjspl label is underspecified. Only gloss the exact
        // definite adjective at issue here. Retain the original tag.
        const adjective = lemma === "ال@حَقّ" && root === "ال@حقق" && pos === "ART@adjspl";
        const purpose = (pos === "hrfnsb@f3l01" || pos === "WAW@hrfnsb@f3l01") &&
            lemma.endsWith("ل@جَرَى") && root?.endsWith("ل@جري");
        const light = lemmas.at(-1) === "إِنْ" && roots.at(-1) === "إنّ" && tags.at(-1) === "hrfinna";
        const isLa = lemmas.at(-1) === "لَا" && roots.at(-1) === "لا";
        const idh = lemmas.at(-1) === "إِذْ" && roots.at(-1) === "إذ";
        const idha = lemmas.at(-1) === "إِذَا" && roots.at(-1) === "إذا";
        const idhan = lemmas.at(-1) === "إِذًا" && roots.at(-1) === "إذا";
        function dualGloss(tag) {
            if (evidence?.family === "edition18") {
                const role = evidence.role;
                if (tag === "hrfgrr" && role === "Oath") return "حرف قسم وجرّ";
                if (tag === "hrfgrr" && role === "MaLam") return "لام الجرّ";
                if (tag === "f3lirr" && role === "Praise") return "فعل ماضٍ جامد للمدح أو الذم";
                if (tag === "DMT" && role === "ElidedV") return "نون الوقاية وياء المتكلم المحذوفة في محل نصب";
                if (tag === "ismorm" && role === "Ulu") return "ملحق بجمع المذكر السالم";
                if (tag === "particle") return ({Exhort:"حرف تحضيض",InitialHatta:"حَتَّى الابتدائية",Kaffa:"ما الكافّة",MaExtra:"ما الزائدة للتوكيد"})[role] || "لام مفتوحة";
                if (tag === "DMT" && role === "Laday") return "ياء المتكلم في محل جر بالإضافة";
            } else if (evidence?.family === "edition19") {
                const role = evidence.role;
                if (tag === "particle") return ({Way:"كلمة تعجب وتنبيه",Law:"لام جواب لو",Result:"لام الجواب",Sworn:"لام التوكيد"})[role] || "أداة";
                if (tag === "DMT" && role === "Extend") return "نون الوقاية وياء المتكلم المحذوفة في محل نصب";
                if (tag === "DMT" && role === "Wail") return "ياء المتكلم المنقلبة ألفًا في النداء";
                if (tag === "DMT" && role === "Return") return "ياء المتكلم المحذوفة في محل جر بالإضافة";
                if (tag === "adjective" && role === "Green") return "صفة من اِدْهَامَّ على وزن اِفْعَالَّ";
            } else if (evidence?.family === "edition20") {
                const role = evidence.role;
                if (tag === "particle") return ({PartLight:"اللام الفارقة",Fariqa:"اللام الفارقة",VEmph:"لام التوكيد",Reply:"لام الجواب",Block:"ما الكافّة",Rub:"ما الكافّة",Extra:"ما الزائدة المؤكدة",Urge:"حرف تحضيض"})[role] || "أداة";
                if (tag === "DMT" && role === "Elide") return "نون الوقاية وياء المتكلم المحذوفة في محل نصب";
                if (tag === "DMT" && tags.some(t=>t.startsWith("adj"))) return "ضمير متصل في محل جر بالإضافة";
                if (tag === "adjective" && role === "Nine") return "اسم فاعل من افعلّ";
                if (tag === "noun" && role === "Site") return "اسم مكان";
                if (tag === "noun" && role === "Mim") return "مصدر ميميّ أو اسم مكان";
                if (tag === "hrfnsb" && role === "VNegative") return "لام الجحود";
                if (tag === "hrfnsb" && role === "VLam") return "لام التعليل";
                if (tag === "hrfinna" && ["Light","LightAn"].includes(role)) return "حرف ناسخ مخفف من الثقيل";
                if (tag === "MA" && role === "Praise") return "ما بعد فعل المدح";
                if (tag === "hrfwsl" && role === "I") return "حرف استدراك";
                if (tag === "ismf3l") return "اسم فعل أمر";
                if (tag === "f3lirr" && role === "Bring") return "فعل أمر جامد";
            } else if (evidence?.family === "edition21") {
                const role = evidence.role;
                if (tag === "particle") return ["AsIf","Restrict"].includes(role) ? "ما الكافّة" : "ما الزائدة للتوكيد";
                if (tag === "noun" && role === "Wonder") return "ما التعجّبية، نكرة تامّة";
                if (tag === "adjective" && ["Chosen","People"].includes(role)) return "صفة مشبّهة على وزن فَيْعِل";
                if (tag === "ismori" && ["Welfare","Ear"].includes(role)) return "اسم يدل على الخير مقابل الشر";
                if (tag === "adjfa3l" && role === "Peace") return "صفة مشبّهة على وزن فَعْل";
                if (tag === "hrfmas" && ["Kullama","Ability","Until","Duration"].includes(role)) return "ما المصدرية الظرفية";
            } else if (evidence?.family === "edition22") {
                const role = evidence.role;
                if (tag === "particle") {
                    if (["WhereMa","WhereverMa"].includes(role)) return "ما الزائدة مع اسم الشرط";
                    if (role === "UrgeFirst") return "الجزء الأول من لَوْمَا التحضيضية";
                    if (role === "UrgeLast") return "الجزء الثاني من لَوْمَا التحضيضية";
                    if (role === "Ruin") return "اللام الفارقة";
                    return "هاء السكت لا محل لها من الإعراب";
                }
                if (tag === "DMT" && lemmas.at(-1) === "ني" && tags.some(t=>t.startsWith("f3l")))
                    return "نون الوقاية وياء المتكلم المحذوفة في محل نصب مفعول به";
                if (tag === "DMT" && role === "Warning") return "ياء المتكلم المحذوفة في محل جر بالإضافة";
                if (tag === "noun" && role === "DearSon") return "اسم مصغّر من ابن، منادى مضاف";
                if (tag === "noun" && role === "Warning") return "اسم بمعنى الإنذار";
                if (tag === "noun" && role === "Succession") return "مصدر واقع موقع الحال";
                if (tag === "ismtak" && role === "Companions") return "منادى مضاف مثنّى منصوب بالياء";
                if (tag === "ismtak" && role === "FatherName") return "اسم مجرور بالياء من الأسماء الخمسة، وهو مضاف";
                if (tag === "ismorm" && ["Parents","ParentsPrayer"].includes(role)) return "اسم مثنّى مجرور بالياء، وهو مضاف";
                if (tag === "ismshrt") return "اسم شرط جازم في محل نصب ظرف مكان";
                if (tag === "hrfmas") return "ما المصدرية الظرفية";
                if (tag === "hrfinna" && role === "LightAn") return "أنْ المخفّفة من الثقيلة";
                if (tag === "nida" && role === "Address") return "أيّ منادى والهاء للتنبيه";
                if (tag === "adjfe33il") return "صيغة مبالغة على وزن فِعِّيل";
                if (tag === "adjnis" && role === "Samiri") return "نسبة مستعملة عَلَمًا في النداء";
            } else if (evidence?.family === "edition23") {
                const role = evidence.role;
                if (tag === "hrfnsb" && role === "Obey") return "لام التعليل، والفعل منصوب بأن مضمرة";
                if (tag === "noun" && role === "Kaayyin") return "اسم مبنيّ للتكثير بمعنى كم الخبرية";
                if (tag === "noun" && role === "Bond") return "اسم منصوب مفعول به";
                if (tag === "ismori" && role === "Maturity") return "اسم يدلّ على بلوغ القوّة، وهو مضاف";
                if (tag === "ismori" && role === "Hasha") return "اسم بمعنى التنزيه";
                if (tag === "ismori" && role === "Other") return "اسم في موضع نعت منصوب وهو مضاف";
                if (tag === "ismori" && role === "AnyForm") return "اسم مبهم مجرور بفي، وهو مضاف";
                if (tag === "ismshrt" && role === "However") return "اسم شرط غير جازم يفيد الكيفية";
                if (tag === "ismshrt" && role === "Whichever") return "اسم شرط جازم في محل نصب مفعول به";
                if (tag === "nida" && role === "Address") return "أيّ منادى والهاء للتنبيه";
                if (tag === "adjspl") return role === "Good" ? "صفة مستعملة استعمال الاسم" : "صفة";
                if (tag === "adjaf3al") return "اسم تفضيل";
                if (tag === "ismnty") return "اسم مرّة";
                if (tag === "ismjm3") return "اسم جنس جمعي";
                if (tag === "ismmas1" && ["Shoving","Seizing","Gaze","Passing"].includes(role))
                    return "مصدر منصوب على المفعول المطلق";
            } else if (evidence?.family === "edition24") {
                const role = evidence.role;
                if (tag === "hrfnaf" && role === "Rebut") return "لَا للردّ على الكلام السابق";
                if (tag === "particle" && role === "Reinforce") return "لَا الزائدة للتوكيد";
                if (tag === "particle" && role === "Ka") return "ما الكافّة";
                if (tag === "particle") return "ما الزائدة للتوكيد";
                if (tag === "f3lirr") return role === "Praise" ? "فعل ماضٍ جامد للمدح" : "فعل ماضٍ جامد للذمّ";
                if (tag === "noun" && role === "Succession") return "ما نكرة موصوفة في محل نصب تمييز";
                if (tag === "adjspl") return "صفة";
                if (tag === "ismori") return "اسم";
                if (tag === "ismnty") return "اسم وحدة";
            } else if (evidence?.family !== "dual") return null;
            if (tag.startsWith("f3l")) {
                const tense = {PERF:"فعل ماضٍ",IMPF:"فعل مضارع",IMPV:"فعل أمر"}[evidence.verb];
                if (tense) return tense + (tag.endsWith("pas") ? " مبني للمجهول" : "");
            }
            if (tag === "DMT") {
                if (tags.includes("hrfinna")) return "ضمير متصل في محل نصب اسم الحرف الناسخ";
                if (tags.some(t=>t.startsWith("f3l"))) return "ضمير متصل في محل نصب مفعول به";
                if (tags.at(-2) === "hrfgrr") return "ضمير متصل في محل جر بحرف الجر";
                return "ضمير متصل في محل جر بالإضافة";
            }
            if (tag === "dmm") return "ضمير نصب منفصل";
            if (tag === "adjaf3alfa3la2" && evidence.role === "Ghulf") return "غُلْفٌ · جمع أَغْلَف، خبر مرفوع";
            if (tag === "adjasuad") return "صفة لون";
            if (tag === "particle") return ({Oath:"لام موطئة للقسم",Ma155:"ما الزائدة للتوكيد",LamV:"لام مفتوحة",Copu:"لام مفتوحة"})[evidence.role] || "لام التوكيد";
            return null;
        }
        const gloss = tag => dualGloss(tag) || (
            evidence?.family === "mushaf" && tag === "DMT" && pos === "ismorf@DMT" &&
                lemma === "لَعْنَة@ي" && root === "لعن@ي" ? "ياء المتكلم في محل جر مضاف إليه" :
            evidence?.family === "mushaf" && tag === "ismAll" ? "لفظ الجلالة في النداء" :
            evidence?.family === "mushaf" && tag === "f3l04" ? "فعل مضارع معلوم من " + lemma :
            evidence?.family === "mushaf" && tag === "f3l01" && lemma === "أَمَرَ" ? "فعل ماضٍ من أَمَرَ" :
            evidence?.family === "mushaf" && tag === "hrfstf" ? "همزة الاستفهام" :
            evidence?.family === "mushaf" && tag === "DMT" && tags.includes("hrfinna") ? "نا في محل نصب اسم إنّ" :
            evidence?.family === "mushaf" && tag === "DMT" && tags.some(c => c.startsWith("f3l")) ? "ضمير متصل في محل نصب مفعول به" :
            evidence?.family === "mushaf" && tag === "particle" ? "اللام الفارقة" :
            evidence?.family === "mushaf" && tag === "f3l01" && lemmas.includes("هَدَى") ? "فعل أمر من هَدَى" :
            evidence?.family === "mushaf" && tag === "f3l01" && roots.includes("لعن") ?
                (evidence.label.includes("فعل أمر") ? "فعل أمر من لَعَنَ" : "فعل ماضٍ من لَعَنَ") :
            evidence?.family === "mushaf" && tag === "f3l01pas" ? "فعل ماضٍ مبني للمجهول" :
            evidence?.family === "mushaf" && tag === "adj1pas" ? "اسم مفعول" :
            evidence?.family === "jaa" && tag === "DMT" ? "ضمير متصل في محل نصب مفعول به" :
            evidence?.family === "jaa" && tag === "hrfstf" ? "همزة الاستفهام" :
            evidence?.family === "jaa" && tag === "particle" ? "لام جواب لولا" :
            evidence?.family === "jaa" && tag === "f3l01" ? "فعل ماضٍ من جَاءَ" :
            evidence?.family === "jaa" && tag === "f3l01pas" ? "جِيءَ، فعل ماضٍ مبني للمجهول" :
            evidence?.role === "OATH_C" && tag === "particle" ? "اللام الموطئة للقسم" :
            evidence?.role === "LF_MIN" && tag === "lamibt" ? "اللام الفارقة بعد إِنْ المخففة" :
            evidence?.role === "GIVEN" && tag === "f3l04pas" ? "أُوتِيَ، ماضٍ مبنيّ للمجهول من آتَى" :
            evidence?.role === "DENY2" && tag === "f3l02" ? "فعل مضارع مرفوع بثبوت النون، وألف الاثنين فاعل" :
            evidence?.role === "BELIEVE" && tag === "f3l04" ? "فعل ماضٍ، ونا المتكلمين فاعل" :
            evidence?.role === "GUARD_I" && tag === "f3l08" ? "فعل أمر من اِتَّقَى" :
            evidence?.role === "GUARD_P" && tag === "f3l08" ? "فعل ماضٍ من اِتَّقَى" :
            evidence?.role === "SEE_SUB" && tag === "f3l01" ? "مضارع منصوب بحذف النون من رَأَى" :
            ["SEE_NEG","SEE_COND"].includes(evidence?.role) && tag === "f3l01" ? "مضارع مجزوم بحذف النون من رَأَى" :
            evidence?.role === "AFL" && tag === "FA" ? "فاء الربط" :
            evidence?.role === "AFL" && tag === "hrfstf" ? "همزة الاستفهام" :
            evidence?.role === "NZI" && tag === "f3l04" ? "فعل أمر للدعاء من أَنْزَلَ" :
            evidence?.role === "NZA" && tag === "f3l04" ? "ماضٍ معلوم على وزن أَفْعَلَ" :
            evidence?.role === "NZP" && tag === "f3l04pas" ? "ماضٍ مبنيّ للمجهول على وزن أُفْعِلَ" :
            evidence?.role === "WTI" && tag === "f3l08" ? "فعل أمر من اِتَّقَى" :
            evidence?.role === "WTP" && tag === "f3l08" ? "فعل ماضٍ من اِتَّقَى" :
            evidence?.role === "CAME" && tag === "DMT" ? "ضمير متّصل في محل نصب مفعول به" :
            evidence?.role === "LOVE" && tag === "f3l04" ? "فعل مضارع من أَحَبَّ" :
            evidence?.role === "LAM" && tag === "hrfjzm" ? "حرف نفي وجزم وقلب" :
            evidence?.role === "WHY" && tag === "ismstfh" ? "لام الجرّ مع ما الاستفهامية" :
            evidence?.role === "IN_SRC" && tag === "zrfmak" ? "اسم مكان مجرور بمِنْ" :
            evidence?.role === "IN_REL" && tag === "zrfmak" ? "ظرف مكان للعلاقة أو الاعتبار" :
            evidence?.role === "IN_PRES" && tag === "zrfmak" ? "ظرف مكان للحضور أو القرب" :
            evidence?.role === "WL" && tag === "hrfwsl" ? "حرف استدراك غير عامل" :
            evidence?.role === "WK" && tag === "hrfinna" ? "لَكِنَّ المشددة الناسخة" :
            evidence?.role === "AZ" && tag === "particle" ? "أَنْ الزائدة" :
            evidence?.role === "EL" && tag === "hrfnaf" ? "لَا الزائدة للتوكيد" :
            evidence?.role === "LR" && tag === "hrfexc" ? "لَمَّا بمعنى إلّا" :
            evidence?.role === "LD" && tag === "hrfmas" ? "مَا المصدرية الظرفية" :
            (evidence?.role === "LI" || evidence?.role === "AL") && tag === "hrfinna" ? "أَنْ المخففة من الثقيلة" :
            evidence?.role === "AV" && tag === "f3l01" ? "فعل ثلاثي مجرّد، مضارع للمتكلم" :
            idh && tag === "zrfzam" ? "إِذْ الزمانية" :
            idha && tag === "zrfzam" ? "إِذَا الزمنية المحضة" :
            idha && tag === "ismshrt" && evidence?.role === "COND" ? "إِذَا الشرطية غير الجازمة" :
            idha && tag === "hrfmufj" ? "إِذَا الفجائية" :
            idhan && tag === "hrfjwb" ? "إِذًا الجوابية" :
            isLa && tag === "hrfjzm" ?
            (evidence?.reason === "prayer" ? "لَا الدعائية الجازمة" : "لَا الناهية الجازمة") :
            isLa && tag === "hrfnaf" && evidence?.role === "JINS" ? "لَا النافية للجنس" :
            isLa && tag === "hrfnaf" && evidence?.role === "OATH" ? "لَا مع القَسَم" :
            light && tag === "hrfinna" ? "إِنْ المخففة من الثقيلة" :
            adjective && tag === "adjspl" ? "صفة" :
            purpose && tag === "hrfnsb" ? "لام التعليل" : null);
        function line(box, label, value, dir) {
            if (!value) return;
            const row = document.createElement("span");
            row.style.display = "block";
            const content = document.createElement("bdi");
            content.dir = dir;
            content.textContent = value;
            row.append(label + " ", content);
            box.append(row);
        }
        function block() {
            const box = document.createElement("span");
            box.style.display = "block";
            box.style.padding = "0.35em 0";
            parent.append(box);
            return box;
        }
        if (lemmas.length > 1 && lemmas.length === tags.length) {
            const stem = mainSegment(lemmas, roots, tags, evidence);
            const summary = block();
            if (stem) {
                line(summary, "Main lemma", stem.lemma, "rtl");
                line(summary, "Main root", stem.root || "Not isolated", stem.root ? "rtl" : "ltr");
                const mainPos = document.createElement("span");
                mainPos.className = "main-pos";
                mainPos.append("Main POS ");
                append(mainPos, stem.pos, gloss(stem.pos));
                summary.append(mainPos);
            } else {
                line(summary, "Main segment", "Not established", "ltr");
            }
            for (let i = 0; i < tags.length; i++) {
                const segment = block();
                segment.style.borderInlineStart = "2px solid #c7d7ca";
                segment.style.marginBlock = "0.35em";
                segment.style.paddingInlineStart = "0.6em";
                line(segment, "Segment " + (i + 1), lemmas[i], "rtl");
                if (roots.length === lemmas.length) line(segment, "AAW2 root field", roots[i], "rtl");
                append(segment, tags[i], gloss(tags[i]));
            }
            if (roots.length && roots.length !== lemmas.length) {
                line(block(), "AAW2 root field (unsegmented)", root, "rtl");
            }
        } else {
            const reading = block();
            line(reading, "Lemma", lemma, "rtl");
            line(reading, "Root", pos === "INL" ? "لا جذر معجمي" : root, "rtl");
            for (const tag of tags) append(block(), tag, gloss(tag));
            if (!tags.length && category) line(reading, "Category", category, "auto");
        }
    }
    window.aawPublicPos = {describe, append, appendReading, mainSegment};
})();
