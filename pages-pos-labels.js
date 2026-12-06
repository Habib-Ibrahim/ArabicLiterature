"use strict";
(() => {
    const labels = {"noun":"اسم","verb":"فعل","adjective":"صفة","particle":"حرف أو أداة","ART":"\"ال\" التعريف","DMT":"الضمائر المتصلة (ضمير متصل)","FA":"الفاء (وظائف متهدّدة)","MA":"(ما)","SIN":"سين الاستقبال (سَـ)","WAW":"الواو (وظائف متعدّدة)","adj10act":"اسم فاعل من الصيغة العاشرة (مُسْتَفْعِلٌ)","adj10pas":"اسم مفعول من الصيغة العاشرة (مُسْتَفْعَلٌ)","adj1act":"اسم فاعل من الصيغة الأولى (فَاعِلٌ)","adj1pas":"اسم مفعول من الصيغة الأولى (مَفْعُولٌ)","adj2act":"اسم فاعل من الصيغة الثانية (مُفَعِّلٌ)","adj2pas":"اسم مفعول من الصيغة الثانية (مُفَعَّلٌ)","adj3act":"اسم فاعل من الصيغة الثالثة (مُفَاعِلٌ)","adj3pas":"اسم مفعول من الصيغة الثالثة (مُفَاعَلٌ)","adj4act":"اسم فاعل من الصيغة الرابعة (مُفْعِلٌ)","adj4pas":"اسم مفعول من الصيغة الرابعة (مُفْعَلٌ)","adj4rad1act":"اسم فاعل (من مجرّد رباعي) (مُتَرْجِم)","adj4rad1pas":"اسم مفعول (من مجرّد رباعيّ) (مُتَرْجَم)","adj4rad2act":"اسم فاعل (من مزيد رباعي) (مُتَتَرْجِم)","adj4rad4act":"اسم فاعل (من مزيد رباعي) (مُقْشَعِرّ)","adj5act":"اسم فاعل من الصيغة الخامسة (مُتَفَعِّلٌ)","adj5pas":"اسم مفعول من الصيغة الخامسة (مُتَفَعَّلٌ)","adj6act":"اسم فاعل من الصيغة السادسة (مُتَفَاعِلٌ)","adj6pas":"اسم مفعول من الصيغة السادسة (مُتَفَاعَلٌ)","adj7act":"اسم فاعل من الصيغة السابعة (مُنْفَعِلٌ)","adj7pas":"اسم مفعول من الصيغة السابعة (مُنْفَعَلٌ)","adj8act":"اسم فاعل من الصيغة الثامنة (مُفْتَعِلٌ)","adj8pas":"اسم مفعول من الصيغة الثامنة (مُفْتَعَلٌ)","adjaf3al":"صفة وزن (أفعل)","adjaf3alfa3la2":"صفة وزن (أفعل/فعلاء)","adjfa33al":"صفة وزن (فعّال)","adjfa3al":"صفة وزن (فَعَل)","adjfa3el":"صفة وزن (فَعِل)","adjfa3l":"صفة وزن (فَعْل)","adjfa3lan":"صفة وزن (فَعلان)","adjfa3ol":"صفة وزن (فَعُل)","adjfa3oul":"صفة وزن (فَعول)","adjfaiil":"صفة وزن (فَعيل)","adjfe33il":"صفة وزن (فِعّيل)","adjfo3l":"صفة وزن (فُعْل)","adjmef3al":"صفة وزن (مِفعال)","adjnis":"نسبة) (كِتَابِيّ، شَمْسِيّ...)","adjspl":"حال...","dmm":"الضمائر المنفصلة (النصب) (إياه-إياك)","f3l01":"مجرّد على وزن \"فعل\" (فَعلَ)","f3l02":"مزيد على وزن \"فعّل\" (فَعَّلَ)","f3l03":"مزيد على وزن \"فاعل\" (فَاعَلَ)","f3l04":"مزيد على وزن \"أفعَل\" (اَفْعَلَ)","f3l05":"مزيد على وزن \"تفعّل\" (تَفَعَّلَ)","f3l06":"مزيد على وزن \"تفاعل\" (تَفَاعَلَ)","f3l07":"مزيد على وزن \"انفعل\" (اِنْفَعَلَ)","f3l08":"مزيد على وزن \"افتعل\" (اِفْتَعَلَ)","f3l09":"مزيد على وزن \"افعلّ\" (اِفْعَلَّ)","f3l10":"مزيد على وزن \"استفعل\" (اِسْتَفْعَلَ)","f3l11":"مزيد على وزن \"اِفْعالّ\" (اِفْعَالَّ)","f3l12":"مزيد على وزن \"افعوعل\" (اِفْعَوْعَلَ)","f3l13":"مزيد على وزن \"افْعَوَّلَ\" (اِفْعَوَّلَ)","f3l4rad1":"مجرّد رباعيّ على وزن \"فعلَلَ\" (تَرْجَمَ)","f3l4rad2":"مزيد رباعيّ على وزن \"تفعلَلَ\" (تَقَهْقَرَ)","f3l4rad4":"مزيد رباعي على وزن \"افْعَلَلّ\" (اِطمَأَنَّ)","f3l4rad5":"افعَلَلْ إرعوى","f3lirr":"فعل جامد","hrf3ard":"حرف عرض","hrfcll":"حرف نداء","hrfexc":"أداة استثناء","hrfgrr":"حرف جرّ","hrfinna":"الأحرف المشبّهة بالفعل","hrfjwb":"حرف جواب (نعم)","hrfjzm":"أداة جزم","hrfmas":"حرف مصدري","hrfmufj":"إذا الفجائيّة","hrfnaf":"حرف نفي","hrfnsb":"أداة نصب","hrfsrt":"حرف شرط","hrfstf":"حرف استفهام","hrfstqb":"حرف استقبال","hrfta7kik":"حرف تحقيق","hrftfsl":"أداة تفصيل","hrftfsr":"حرف تفسير","hrftnbh":"حرف تنبيه","hrftswiya":"همزة التسوية","hrftwq3":"حرف تقليل","hrfwsl":"حرف عطف","inmnsb":"اسم علم أو نسبة (الْخُرَاسَانِيّ)","ism4mas":"مصدر من الوزن \"أفعل\" (إِفْعَالٌ)","ism4mas1":"مصدر من الوزن \"فعلل\" (تَرْجَمَة)","ism4mas2":"مصدر من الوزن \"تفعلل\" (تَكَرْدُس)","ism4mas4":"مزيد رباعي على وزن \"افْعَلَلّ\" (اِطمَأَنَّ)","ismAll":"أسماء حسنى","ismcit":"اسم مدينة","ismdem":"اسم إشارة","ismexc":"اسم استثناء","ismf3l":"اسم فعل","ismfemplutak":"اسم مؤنّث (جمعه تكسير)","ismfempluunk":"اسم مؤنث (لا جمع له)","ismfor":"أسماء أعجميّة","ismhayw":"اسم حيوان","ismjm3":"اسم جمع","ismlqb":"اسم علم (لقب) (الْمَأْمُون)","ismma5":"مصدر من الوزن \"تفعّل\" (تَفَعُّلٌ)","ismmas1":"مصدر من الوزن \"فعل\"","ismmas10":"مصدر من الوزن \"استفعل\" (اِسْتِفْعَالٌ)","ismmas2":"مصدر من الوزن \"فعّل\" (تَفْعِيلٌ)","ismmas3":"مصدر من الوزن \"فاعل\" (مُفَاعَلَةٌ، فِعَالٌ)","ismmas4":"مصدر من الوزن \"أفعل\" (إِفْعَالٌ)","ismmas5":"مصدر من الوزن \"تفعّل\" (تَفَعُّلٌ)","ismmas6":"مصدر من الوزن \"تفاعل\" (تَفَاعُلٌ)","ismmas7":"مصدر من الوزن \"انفعل\" (اِنْفِعَال)","ismmas8":"مصدر من الوزن \"افتعل\" (اِفْتِعَال)","ismmas9":"مصدر من الوزن \"افعلّ\" (اِفْعِلاَلٌ)","ismmorm":"اسم مذكّر (جمعه مذكر سالم)","ismmplf":"اسم مذكّر (جمعه مؤنّث سالم)","ismmth":"أسماء الأشهر","ismnbt":"اسم نبات","ismnsb":"اسم علم أو نسبة (الْخُرَاسَانِيّ)","ismnty":"اسم وحدة (زَجْرَة)","ismorf":"اسم مؤنّث (جمعه مؤنّث سالم)","ismori":"اسم مذكّر (لا جمع له)","ismorm":"اسم مذكّر (جمعه مذكر سالم)","ismprs":"اسم علم","ismreg":"اسم دولة","ismshrt":"اسم شرط","ismstfh":"اسم استفهام","ismtak":"اسم مذكّر (جمعه تكسير)","ismtrb":"اسم شعب","ismwsl":"اسم موصول","kamkhab":"كم خبريّة","lamamr":"لام الأمر","lamibt":"لام ابتداء","lamz":"اللام المزحلقة","nida":"نداء","nountwk":"نون توكيد","prnprs":"ضمير منفصل (الرفع) (أَنَا، أَنْتَ، هُوَ ...)","rmqcard":"عدد أصلي (أَحَدٌ، إِثْنَانِ، ثَلاَثَةٌ...)","rqmcard":"عدد أصلي (أَحَدٌ، إِثْنَانِ، ثَلاَثَةٌ...)","rqmord":"عدد ترتيبي (أَوَّلٌ، ثَانٍ، ثَالِثٌ...)","talkhis":"اختصار","zrfmak":"ظروف مكان","zrfzam":"ظروف زمان","f3l01pas":"مجرّد على وزن \"فعل\" (فَعلَ) (رمز المبني للمجهول)","f3l02pas":"مزيد على وزن \"فعّل\" (فَعَّلَ) (رمز المبني للمجهول)","f3l03pas":"مزيد على وزن \"فاعل\" (فَاعَلَ) (رمز المبني للمجهول)","f3l04pas":"مزيد على وزن \"أفعَل\" (اَفْعَلَ) (رمز المبني للمجهول)","f3l05pas":"مزيد على وزن \"تفعّل\" (تَفَعَّلَ) (رمز المبني للمجهول)","f3l06pas":"مزيد على وزن \"تفاعل\" (تَفَاعَلَ) (رمز المبني للمجهول)","f3l07pas":"مزيد على وزن \"انفعل\" (اِنْفَعَلَ) (رمز المبني للمجهول)","f3l08pas":"مزيد على وزن \"افتعل\" (اِفْتَعَلَ) (رمز المبني للمجهول)","f3l09pas":"مزيد على وزن \"افعلّ\" (اِفْعَلَّ) (رمز المبني للمجهول)","f3l10pas":"مزيد على وزن \"استفعل\" (اِسْتَفْعَلَ) (رمز المبني للمجهول)","f3l11pas":"مزيد على وزن \"اِفْعالّ\" (اِفْعَالَّ) (رمز المبني للمجهول)","f3l12pas":"مزيد على وزن \"افعوعل\" (اِفْعَوْعَلَ) (رمز المبني للمجهول)","f3l13pas":"مزيد على وزن \"افْعَوَّلَ\" (اِفْعَوَّلَ) (رمز المبني للمجهول)","f3l4rad1pas":"مجرّد رباعيّ على وزن \"فعلَلَ\" (تَرْجَمَ) (رمز المبني للمجهول)","f3l4rad2pas":"مزيد رباعيّ على وزن \"تفعلَلَ\" (تَقَهْقَرَ) (رمز المبني للمجهول)","f3l4rad4pas":"مزيد رباعي على وزن \"افْعَلَلّ\" (اِطمَأَنَّ) (رمز المبني للمجهول)","f3l4rad5pas":"افعَلَلْ إرعوى (رمز المبني للمجهول)","f3lirrpas":"فعل جامد (رمز المبني للمجهول)"};
    function describe(value) {
        if (typeof value !== "string" || !value.trim()) return [];
        return value.split("@").map(code => ({
            code,
            arabic: Object.hasOwn(labels, code) ? labels[code] : null,
        }));
    }
    function append(parent, value) {
        describe(value).forEach(({code, arabic}, index) => {
            if (index) parent.append(" + ");
            const meaning = document.createElement("bdi");
            meaning.lang = "ar";
            meaning.dir = "rtl";
            meaning.textContent = arabic || "رمز غير مفسر";
            const raw = document.createElement("bdi");
            raw.dir = "ltr";
            raw.textContent = code;
            parent.append(meaning, " (", raw, ")");
        });
    }
    function appendReading(parent, {lemma, root, pos, category}) {
        const parts = value => typeof value === "string" && value ? value.split("@") : [];
        const lemmas = parts(lemma), roots = parts(root), tags = parts(pos);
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
            for (let i = 0; i < tags.length; i++) {
                const segment = block();
                segment.style.borderInlineStart = "2px solid #c7d7ca";
                segment.style.marginBlock = "0.35em";
                segment.style.paddingInlineStart = "0.6em";
                line(segment, "Segment " + (i + 1), lemmas[i], "rtl");
                if (roots.length === lemmas.length) line(segment, "AAW2 root field", roots[i], "rtl");
                append(segment, tags[i]);
            }
            if (roots.length && roots.length !== lemmas.length) {
                line(block(), "AAW2 root field (unsegmented)", root, "rtl");
            }
        } else {
            const reading = block();
            line(reading, "Lemma", lemma, "rtl");
            line(reading, "Root", root, "rtl");
            for (const tag of tags) append(block(), tag);
            if (!tags.length && category) line(reading, "Category", category, "auto");
        }
    }
    window.aawPublicPos = {describe, append, appendReading};
})();
