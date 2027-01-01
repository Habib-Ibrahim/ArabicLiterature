"use strict";
(() => {
    const cache = new Map();
    const states = {
        pool_unavailable: "Cached candidates unavailable",
        no_suggestion: "No contextual suggestion",
        suggested: "Contextual suggestion",
    };
    const load = (url, compressed = false) => {
        if (!cache.has(url)) {
            if (cache.size >= 24) cache.delete(cache.keys().next().value);
            cache.set(url, fetch(url).then(async response => {
                if (!response.ok) throw Error("Analysis file unavailable");
                if (!compressed) return response.json();
                const bytes = new Uint8Array(await response.arrayBuffer());
                if (bytes[0] !== 31 || bytes[1] !== 139) return JSON.parse(new TextDecoder().decode(bytes));
                return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).json();
            }).catch(error => { cache.delete(url); throw error; }));
        }
        return cache.get(url);
    };
    const lexical = (lemma, root, pos) => lemma || root || pos ? {lemma, root, pos} : null;

    async function readLegacy(work, token) {
        const manifest = await load("./analysis-manifest.json");
        if (manifest.format !== "per-work-site-table-and-chunk-packs-v1") throw Error("Unsupported analysis format");
        const entry = manifest.works[work.id];
        if (!entry || entry.source_sha256 !== work.source_sha256) throw Error("Analysis source differs from the text");
        const prefix = work.id + ".w";
        const ordinal = Number(token.id.slice(prefix.length));
        if (!token.id.startsWith(prefix) || !Number.isSafeInteger(ordinal) || ordinal < 1) throw Error("Invalid token ID");
        const route = entry.packs.find(([first, last]) => first <= ordinal && ordinal <= last);
        if (!route) throw Error("No published analysis for this token");
        const [start,, site] = route;
        if (!/^ArabicLiterature(?:-Volumes-[23])?$/.test(site)) throw Error("Invalid analysis site");
        const base = "../" + site + "/analysis/" + work.id + "/";
        const [[first, ids, extras], table] = await Promise.all([
            load(base + start + ".json.gz", true), load(base + "table.json.gz", true),
        ]);
        if (first !== start) throw Error("Analysis pack does not match the token range");
        const offset = ordinal - first;
        const row = table[ids[offset]];
        if (!Array.isArray(row) || row.length !== 10) throw Error("Analysis record unavailable");
        const [lemma, root, pos, status, scope, pl, pr, pp, preferenceStatus, contextState] = row;
        const [, suggestions, heuristic] = extras.find(extra => extra[0] === offset) || [null, [], null];
        return {form: lexical(lemma, root, pos), preference: lexical(pl, pr, pp), status, scope, preferenceStatus,
                contextState, suggestions, heuristic, predictionBundle: entry.predictions_sha256};
    }

    // A separate edition of attested readings in the Lisān, outside Phase I.
    const lisanWork = "openiti_360f74a2cb9aafbf822916ff";
    let lisanDecisions, reportNouns;
    async function attested(work, token, legacy) {
        if (work.id!==lisanWork || work.source_sha256!=="34fa56710a5b701532a34cb70f8fe440b261e80ae3c40d9667d18b65be7ed86d") return null;
        if (token.surface==="حديث" && !legacy.form && !legacy.preference && legacy.status==="unresolved_candidate") {
            if (!reportNouns) reportNouns=fetch("./analysis-lisan/L03.1/hadith.json").then(async r=>{
                if(!r.ok) throw Error("Lisān report data unavailable");
                const bytes=await r.arrayBuffer();
                const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");
                if(hash!=="2b0a41dc2ed45156502b36bef7a5219dea4c4bcfe7f6cff01198e5a62c160598")throw Error("Lisān report version mismatch");
                const data=JSON.parse(new TextDecoder().decode(bytes));
                return new Map(data.examples.map(([ordinal,p,cue])=>[data.work+".w"+String(ordinal).padStart(8,"0"),
                    {ordinal,after:data.reading,report:true,reason:"في صيغة «"+cue+" حديث» قرأنا حَدِيث اسمًا بمعنى الخبر، وجمعه أحاديث."}]));
            }).catch(error=>{reportNouns=undefined;throw error;});
            return (await reportNouns).get(token.id)||null;
        }
        if (!lisanDecisions) {
            lisanDecisions = fetch("./analysis-lisan/L03.1/decisions.jsonl").then(async r=>{
                if(!r.ok) throw Error("Lisān decisions unavailable");
                const bytes=await r.arrayBuffer();
                const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");
                if(digest!=="0db7c2c6170bb82ef061851d51b9a349f444b5d8611347b5615a2b3cc99696d6") throw Error("Lisān version mismatch");
                return new Map(new TextDecoder().decode(bytes).trimEnd().split("\n").map(line=>{
                    const row=JSON.parse(line);
                    return [row.token,row];
                }));
            }).catch(error=>{lisanDecisions=undefined;throw error;});
        }
        const row=(await lisanDecisions).get(token.id);
        if (!row) return null;
        const old = row.layer==="Form" ? legacy.form : legacy.preference;
        if (row.surface!==token.surface || !old ||
            JSON.stringify([old.lemma,old.root,old.pos])!==JSON.stringify(row.before))
            throw Error("Lisān witness mismatch");
        return row;
    }

    const reviewCache=new Map();
    const releases={
        "L03.2":"632b888b5c496cae68b178ef0ee6f97eaa5ebcdea264eceafab8421a21306134",
        "L03.3":"6c29a2e9253de343e3fc3cabe92157d58d5ea1d83b7881dc0399256e91accf80",
        "L03.4":"ceb9d04f0287a6b74a7c898b6d590ec58ad53d9ea22273b1ac4207443ced760a",
        "L03.5":"1cd92d2805903879ddb916594f42b20d2fcb897758b548f675e209cca55ec588",
        "L03.6":"112ee7e364dd600c2772603f0e6536853be6a6ad8c0f28bd3671424a9774b356",
        "L03.7":"76bda4927bc9570bf4d241912c9052b83b8d773907516f70ba6faf6ad4f381f8",
        "L03.8":"dc65706ff1ef71ce7d74701370c5ba6781924d9533cae4a0f6e73eef52de6ffa",
        "L03.9":"99a238391f4e789ef7aad1a17071b8a811f208a182b86fc8b34d6207a69cb402",
        "L03.10":"d5159d7d84a8a479fc2856aa44ffa5ddf3360b39ff488750995264fbfc7a9e61",
        "L03.11":"8fff9fabab18b9feace889082b73b2f2db0b337c0b554a3075c951df52233052",
        "L03.12":"a50df6b5c82f491f9c43a3c155c737014a96f1fce3ccc6e77dc79f171e5734cc",
        "L03.13":"e258da254bbe598a8e63543d500d27c5657396175355b3ea25ef26592349bbf7",
        "L03.14":"58bb075146203f8e666166f9597bb9c9ce05992c17d288fffd2311a29863cbbe",
        "L03.15":"7e38deeaf0f580b8145b0c8d831ffaa9c5c2d67fc1b033aeb177958086404fa6",
        "L03.16":"e71c4c9e3c7db6c2838dfc8ccb77e04e248d09541a826203c20830295357f5fb",
        "L03.17":"2019ac25398dc285dbb23cb7bdd0839c5437ef9e619d0e8d3ee04351cf3b998b",
        "L03.18":"b42649b61c9bbc75c1cb0b5cce06efccc1ee84267a17de983f5bd569520d56e9",
        "L03.19":"aef7af44dc564bff436e2e04014c3af13a584d34eeda5e0284fec569b3d2f130",
        "L03.20":"07be4f76496d4ddcb7d38cbbfad301f83f62e441fd894cbb7bad3c86d8bebab0",
        "L03.21":"b997da59f1b9415cd696754daa4de6483e4ea0fef72da85cabb0599e99dc52cd",
        "L03.22":"61e5c11aec27cedd561133a4a7970d8024dd6b47ce787c6ae1b66cc5f86d2838",
        "L03.23":"35bfcf5bc97c367f4669162f381db8f32400c06b1e0e5b6de4e7fe36b1e829bf",
        "L03.24":"9da7c647e0b6dbf45cc1a92b158f2967b3fbdd0f7c03f374a69add3c4ce67920",
        "L03.25":"b990d9cfa290677375920ec266beb324286fc84adb0d1d6ea8301da9417246b9",
        "L03.26":"2d094311188fd317ccdd63574fbe908cfd2cf51b94edb3b7c9e88ab8b4a8da26",
        "L03.27":"41887efc1765385a7e31c37207b8bb8dd63bf75afa00acbfcf071cbfcb4cf184",
        "L03.28":"48743a5fbcf8944032d83601bc46a35fab22abb4644255af21686bfb83bef768",
        "L03.29":"60f106c30524887e804d60e81b70c03ce2f0e722366d4617a1479178e421c302",
        "L03.30":"43035cd063c2304735c0acf93fcb35389fb46c4ff5ef2a63fff9f44d17a189ae",
        "L03.31":"1fab67159b8cc1c52b942f67e75c192bcbbebd854a2c3c3de5bf670259dbc0b8",
        "L03.32":"6fc7ca9a9f818113faed40ae7990894b1ebefb739de1d95138e8cf3ee13301f4",
        "L03.33":"0337a770cf459bb0d14b3496291d7911a273eb753ee6f1c6a419b56009615a0d",
        "L03.34":"1317f7ca081521f8338610f16b35497dd67e4e0e6ae6dccd659bea395bb49bea",
        "L03.35":"1971a65ae2302503b6aebc9cb3e492b7fdc198ec208b1fe2b6796f69b1ea7fcc",
        "L03.36":"f2560ac706959127f25d35bccf5c720d88252c2975918250ed352a5879050bad",
        "L03.37":"1fc8a27c11ddd210e5b6ddbae0fe7a8611d139f51274e41aff9e6cf5661762f4",
        "L03.38":"9fdd36f9049cc5e99d3769536ebd5a845a8fae178d0652c89789590aea6896f4",
        "L03.39":"5d11fcbac210e62e2f821300e185286db1d05e37025968a371f4dbeee4289a62",
        "L03.40":"4f9d2945e25ffe15c73e2f5e70b29bfe99166f189bd0e10753b3017d941028ff",
        "L03.41":"037a3079c621382ae55a80c62e5a0547e2605c7aad47f9a582adabcc329049a3",
        "L03.42":"3ab513879796d4d8283e89805c6ae07a0652bd5da7855dba3bddd420819ffe2a",
        "L03.43":"1e22fd31b3bef734b4962806c525bcac99b089c3c32991f4a46775d2be48ebe2",
        "L03.44":"29ee4b4852e0bc01dc047281f5a8a5c93ae53860f54e53665a36bf5a3c5860ab",
        "L03.45":"047064b4f122b14a9d03423b51cf1811e6ad31246c0f4f4456ddf5868d441b3a",
        "L03.46":"49228b11a760ad897618ed355b99d42dd71a8045bb7795190baac1925057086e",
        "L03.47":"0dac3ca66b6a0e575d3177dc53b1ba76e3b59eb2d473c1d769580d6ca654efae",
        "L03.48":"b4d012bccd69f7964879f1314b0f6179ae52ecb9f7a056373cd8e0a4280331fb",
        "L03.49":"aacb3d109746a8a5ffb16102d52cce5537b106b97e2419da7b0e70c91bbb5ec6",
        "L03.50":"ee10ba07b5964acfa0ab981cd904f3adf3851aec400cf40659a6003ba434939b",
        "L03.51":"38ebcc84330b3ecf0e20f243429d2a7141627e1739dc31622c61ce7edae9c32a",
        "L03.52":"8e3308d8ac9c52fa8c3ec00a8c9eb2fb103d0677aca296632de84ab198475d9c"
    };
    async function priority(work,token,legacy,edition) {
        if(work.id!==lisanWork || work.source_sha256!=="34fa56710a5b701532a34cb70f8fe440b261e80ae3c40d9667d18b65be7ed86d" ||
           legacy.form || legacy.preference) return null;
        if(!reviewCache.has(edition)) reviewCache.set(edition,fetch("./analysis-lisan/"+edition+"/reader.json.gz").then(async response=>{
            if(!response.ok) throw Error("Lisān review unavailable");
            let bytes=new Uint8Array(await response.arrayBuffer());
            if(bytes[0]===31 && bytes[1]===139)
                bytes=new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
            const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");
            if(digest!==releases[edition])throw Error("Lisān review version mismatch");
            const data=JSON.parse(new TextDecoder().decode(bytes));
            if(data.release!==edition || data.work!==lisanWork || data.source!==work.source_sha256)throw Error("Lisān edition mismatch");
            const result=new Map();
            const groups=new Map(data.summary.map(row=>[row[0],row]));
            for(const [ordinal,rank,v,rule] of data.ids) {
                const [,surface,prior]=groups.get(rank);
                result.set(data.work+".w"+String(ordinal).padStart(8,"0"),
                  {ordinal,surface,prior,edition,reason:data.notes[rule],rule,after:v?data.readings[v].slice(1):null});
            }
            return result;
        }).catch(error=>{reviewCache.delete(edition);throw error;}));
        const entry=(await reviewCache.get(edition)).get(token.id);
        if(!entry) return null;
        if(entry.surface!==token.surface || entry.prior!==legacy.status)throw Error("Lisān review guard failed");
        return entry;
    }

    const auditWorks = {"openiti_a89f23c872e41e220a1259be":{"path":"./analysis-galen/L04.2/","sha":"07991de20d399d6cb3d4c7f8c25b920513201bda699f4ec579971780bc6d3e70","full":"0cada2a64096903d7402eda5eb9e5afbd0ada8cb021ed9f19f5d1eafb8b30edc","name":"Galen","id":"openiti_a89f23c872e41e220a1259be","source":"12d12f2a96d09d17b3deef3bc01ef7cf949f799532047edecb3d840af0575f2b","release":"L04.2","file":"galen-402.html"},"openiti_c7e612684bcaa4326bb73f45":{"path":"./analysis-jahiz/L05.7/","sha":"ff0a841ec3baa4c4021983c9a5555eaa1b83f067ccf182df005b093696684333","full":"a8ccc5de0eed9fc1e3b8b4f93f45b0db06907b5cd5b7a45621900a1eec128c48","name":"al-Jāḥiẓ","id":"openiti_c7e612684bcaa4326bb73f45","source":"4862a147860fec1be95f82bc1d1495da6e5d71ef254d2a67ff67651f437a573a","release":"L05.7","file":"jahiz-507.html"},"openiti_54f6feff22f084f239402d60":{"path":"./analysis-nabidh/L06.2/","sha":"ca334ca3154c8c477e9b7350a5ed119acb10289cef45be490b3c7afcb96db0d4","full":"ba068fbbc3da4a018517d92e1efb5581bf181f59772cf2f32ec7a823d0d1b38b","name":"al-Jāḥiẓ","id":"openiti_54f6feff22f084f239402d60","source":"eeafa2f937dcd362b3494835a65ffb51b2d4f07601decb962948d5aab917ca2d","release":"L06.2","file":"nabidh-602.html"},"openiti_d169632c7908e4d097de6236":{"path":"./analysis-mughannin/L07.1/","sha":"a756d989ae6067994e318a184f6d3f4598cdca418820eb9a65aec60aaa98af3f","full":"520518569d60ac0fadd4e747aebcaae2f2a24d0b2e3232868aa220547c6f86d3","name":"al-Jāḥiẓ","id":"openiti_d169632c7908e4d097de6236","source":"c290d65dc913e0db80551f149ce2c0fcbcd1667627757b86b9cf1f536f95fd2a","release":"L07.1","file":"mughannin-701.html"},"openiti_86b2dadffd39ce699f87b478":{"path":"./analysis-nisa/L08.1/","sha":"1236e6850a0f3246ae1e9b59e38c7ac47aa80de0b6a48309ddc7e9e93e549df7","full":"f838033753ea8f6e66aa080d8d812b18f12c34e9df602c26d083b3a7ec989fe1","name":"al-Jāḥiẓ","id":"openiti_86b2dadffd39ce699f87b478","source":"06534c9c74ae2b5844c21b1c5455905831e7e127fb6e8b57567ae5047be56baa","release":"L08.1","file":"nisa-801.html"},"openiti_9ec7fde7847e2039baf17241":{"path":"./analysis-turk/L09.1/","sha":"54afe4436df4aa6b50c75241c92c81eed8e6ebacbcce9a59567926be4cdacbf8","full":"491edaf936e75cac15953e5e4ff4e04cd092ebe29b33c63cace0e72702b3acf3","name":"al-Jāḥiẓ","id":"openiti_9ec7fde7847e2039baf17241","source":"eb55cc727878d3bc8f56dec375fbba6b3ba91d18bb240a14c7aaf36f795a49f9","release":"L09.1","file":"turk-901.html"},"openiti_6a9c519e0cb291cdc1cd3a22":{"path":"./analysis-hujaj/L10.2/","sha":"e0aaaa8fb651bc985780b012fc67244138abdd47b31894668397dc1042a72c4e","full":"60dd592d9212da4933176ca046267b6036a82bed93f1e01d4f1f3cb41e6ac41a","name":"al-Jāḥiẓ","id":"openiti_6a9c519e0cb291cdc1cd3a22","source":"b06021433c6caf0d505eef0a8d03b6ac125f61398801ee15e262a9de5e0cc64c","release":"L10.2","file":"hujaj-1002.html"},"openiti_b33492869f31a33edb4f736f":{"path":"./analysis-khalq/L11.1/","sha":"a8da587700deb687ec4174681ec16491d93480efdc87947e816d096396481f77","full":"35b1ff91fe93f9af1301e6dc8ba1bdc14dbdfadba1accfce3e09c3dc89ad2067","name":"al-Jāḥiẓ","id":"openiti_b33492869f31a33edb4f736f","source":"586afe592d073ec171ec2317d51970854a5926d3383e4bf9ce3c921e769c4827","release":"L11.1","file":"khalq-1101.html"},"openiti_a7af071b65e2aa41c7460550":{"path":"./analysis-radd/L12.1/","sha":"7a916219066dd89a23cb8ef0b00b25078c10b648ee94eaba807935fd9717ac8d","full":"9bfae233d4dd37edbc49d8666151100e39866496c2874eee7cb4459d62c01883","name":"al-Jāḥiẓ","id":"openiti_a7af071b65e2aa41c7460550","source":"da5262f155fb1fb584df2b1f22b153778fe7d713af8f6489f8b9bfa6f427591a","release":"L12.1","file":"radd-1201.html"},"openiti_49b3f584443beae210f102b0":{"path":"./analysis-mushabbiha/L13.1/","sha":"b152c9a3915a080ddc2a257e4f1a5826b32d404144fcf599f591d838e88e243d","full":"f57cf79438b6b074f8218d396770b5b9145341c39f5648fc8d916597ab1b559d","name":"al-Jāḥiẓ","id":"openiti_49b3f584443beae210f102b0","source":"776c321966d50e9b0888a93cd0a6985a276061e26c0a44a14dac7441927b2489","release":"L13.1","file":"mushabbiha-1301.html"},"openiti_e96fd32bb3c9c43a92a2c4e4":{"path":"./analysis-uthmaniyya/L14.1/","sha":"4895e0bbea3c94a7c4664cfe7457abc5521199a4ee297d384a0ae0d7d4279543","full":"08fd9fb42d6a85e5521e6fe5c1878366d3010aa356da30bb7f7086b9ce21cd6b","name":"al-Jāḥiẓ","id":"openiti_e96fd32bb3c9c43a92a2c4e4","source":"2d6155a1da39b6769e2704bf031d9fc00b0af12279ca6ed7db90f5d30244635f","release":"L14.1","file":"uthmaniyya-1401.html"},"openiti_107bffd331d92990c58460ba":{"path":"./analysis-marifa/L15.1/","sha":"60747373249ccf14903502199126ee2ecb1cc3398583412d81dcc3a6efb798c8","full":"cf8e75e600e3ab96495fca5f4f694911fa188d8433ac70e938f2eae11b5c172e","name":"al-Jāḥiẓ","id":"openiti_107bffd331d92990c58460ba","source":"89768479f4daee8de395fcf898fcd303be7a905d869ed76c366737530ff8a6e6","release":"L15.1","file":"marifa-1501.html"},"openiti_0eac855564e28dbc59a47e3f":{"path":"./analysis-maad/L16.1/","sha":"a3d7fd90e3a37777d8163805213d075b1bfaf23f6edd22452a3583e719f318cb","full":"406578661e28a88fb747ebc1adf80ea951c371c2b7addf12579b1c4deebf2db8","name":"al-Jāḥiẓ","id":"openiti_0eac855564e28dbc59a47e3f","source":"2d0de75f0929e050aa8d11140f8273030bcee38913fb0d14d0c394d328df57ec","release":"L16.1","file":"maad-1601.html"},"openiti_ac441288a6297ccd543af87e":{"path":"./analysis-jadd/L17.1/","sha":"a30f8229c7475230e16a70101d7fbca659fe7bfadba188f86218c05ad5a6f90a","full":"9878c835f6eaa7decfb09907bb3752e3890a2cf32a3c4eccbafa471a724fc026","name":"al-Jāḥiẓ","id":"openiti_ac441288a6297ccd543af87e","source":"d271d17f22a4f12d2b8db1e5dc5d3e47103f569958deee30301e6285bf824733","release":"L17.1","file":"jadd-1701.html"},"openiti_52a3f1a5fdf0720c48bc0e40":{"path":"./analysis-wukala/L18.1/","sha":"fe0e52015098c8d9fcc2395b3d2fdb7f0dbc94e2fe2092f04e7d1ed5cb12de68","full":"7f731487a2e910e5b37ee87acc62d879a39d23d12bc6a76fbed5519f1fff76eb","name":"al-Jāḥiẓ","id":"openiti_52a3f1a5fdf0720c48bc0e40","source":"9ccffb708e3c8f066bfc3b20846d44b3779149f2df3a9ed9b0bad718c6a4222c","release":"L18.1","file":"wukala-1801.html"},"openiti_09106f4123176601632b9832":{"path":"./analysis-awtan/L19.1/","sha":"02c1f36fd8d26ee189748abe31fd9bdc4d563eaccb059097cd1317e000ca2506","full":"8abb543b0c2c511878655cf3debbde86958d6f9aa20e8ddc448d643e25a3d8ed","name":"al-Awṭān wa-l-buldān · anonymous abridgement","baseline":"legacy","predictions":"6376ed66e236fa8a9181222e446a63b9e8d13c8873c6660b914de7776ff4bacc","version":"AAW2-legacy","id":"openiti_09106f4123176601632b9832","source":"4c55a8f74c22830e2724e2d0d005bb24e30969fe846d37159ad14b63f28793d9","release":"L19.1","file":"awtan-1901.html"},"openiti_cfcd201dbf8f845b9163efa5":{"path":"./analysis-balagha/L20.1/","sha":"8815f58092bafd1addce9454cdc9e7a365356e80bb277db6e1326e1e537a9e3a","full":"aae81764e307e6b89d65dff467f1f5bfff09b3712384238d04e8e795a3e594c5","name":"al-Jāḥiẓ","id":"openiti_cfcd201dbf8f845b9163efa5","source":"734fa7aecc0902056cf121ce1ad2219c8ddad2181ce5afd211f2c38058d0a7b1","release":"L20.1","file":"balagha-2001.html"},"openiti_c0c977529fad6e70f1cb7668":{"path":"./analysis-batn/L21.1/","sha":"96d0337486e151237a4bf3495862f0831b9d31168926a21afdd21083d0c4efe9","full":"d22ecbefa449ca1f980b7d4f50b0b061917078a214e3e9371080289df64e2569","name":"al-Jāḥiẓ","id":"openiti_c0c977529fad6e70f1cb7668","source":"73b027edd3762e49c12e4d5d7e129e5d15082327abaf28648a6af9685d20088b","release":"L21.1","file":"batn-2101.html"},"openiti_abfb5dfd220e290092c3a5c2":{"path":"./analysis-nubl/L22.1/","sha":"6f72e998152c672f35e7c2038bbe1889a414d44857dfc13eb3d7f27b2de7b050","full":"f713e33bcb9c358cdbd7516e2a8507e30d347fa495384b5db3258d889627876d","name":"al-Jāḥiẓ","id":"openiti_abfb5dfd220e290092c3a5c2","source":"971ae39efece1012aaeec9ecf48bb61aca4addb6d9740a17808cac89ed25881f","release":"L22.1","file":"nubl-2201.html"}};
    const audits = new Map();
    async function readAudit(work, token, phase, legacy) {
        const c = auditWorks[work.id];
        const isLegacy=c.baseline==="legacy";
        if(work.source_sha256!==c.source || (isLegacy ? (!legacy || legacy.predictionBundle!==c.predictions || phase.state!=="not_in_phase1") : (phase.version!=="4.0-phase1+L02.24" ||
           !["unresolved","selected"].includes(phase.state)))) throw Error("Source or version mismatch");
        if(!audits.has(work.id)) audits.set(work.id,(async()=>{
            const resp=await fetch(c.path+"reader.json.gz");
            if(!resp.ok) throw Error("Audit unavailable");
            const bytes=new Uint8Array(await resp.arrayBuffer());
            const raw=bytes[0]===31 && bytes[1]===139 ? await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer() : bytes;
            const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",raw)), x=>x.toString(16).padStart(2,"0")).join("");
            if(digest!==c.sha)throw Error("Audit mismatch");
            const data=JSON.parse(new TextDecoder().decode(raw));
            if(data.work!==c.id || data.source!==c.source || data.release!==c.release || data.version!==(isLegacy?c.version:phase.version)) throw Error("Release mismatch");
            return new Map(data.rows.map(row=>[row[0],row]));
        })().catch(error=>{audits.delete(c.id);throw error}));
        const n=Number(token.id.slice(c.id.length+2));
        if(token.id!==c.id+".w"+String(n).padStart(8,"0"))throw Error("Ordinal mismatch");
        const row=(await audits.get(c.id)).get(n);
        if(!row)return null;
        const [ordinal,surface,before,after,state,focus,note,page,line,parts]=row;
        const reading=isLegacy?(legacy.form||legacy.preference):(phase.state==="selected"?phase.reading:null);
        const base=reading?[reading.lemma,reading.root,reading.pos]:[];
        if(surface!==token.surface || JSON.stringify(base)!==JSON.stringify(before))throw Error("Baseline mismatch");
        return {ordinal,surface,after,state,focus,note,page,line,c,parts};
    }

    async function read(work, token) {
        const [legacy, v4] = await Promise.allSettled([
            readLegacy(work,token),
            window.aawPhase1 ? window.aawPhase1.read(work,token) : Promise.reject(Error("AAW2 v4 client unavailable"))
        ]);
        const phase1 = v4.status === "fulfilled" ? v4.value : {state:"unavailable"};
        if (legacy.status === "fulfilled") {
            const result={...legacy.value,phase1};
            if (Object.hasOwn(auditWorks,work.id)) {
                try { result.audit=await readAudit(work,token,phase1,legacy.value); }
                catch { result.auditUnavailable=auditWorks[work.id]; }
            }
            if (work.id===lisanWork) {
                try {
                    if(legacy.value.form || legacy.value.preference) {
                        result.lisan=await attested(work,token,legacy.value);
                    } else {
                        const consult=edition=>priority(work,token,legacy.value,edition).catch(()=>{result.lisanUnavailable=true;return null});
                        let review=null;
                        for(const edition of Object.keys(releases).reverse()){
                            review=await consult(edition);
                            if(review)break;
                        }
                        if(review && !review.after) result.lisanHold=review;
                        else result.lisan=review||(token.surface==="حديث"?await attested(work,token,legacy.value):null);
                    }
                }
                catch { result.lisanUnavailable=true; }
            }
            return result;
        }
        if (phase1.state === "selected" || phase1.state === "unresolved")
            return {phase1,legacyUnavailable:true,form:null,preference:null,suggestions:[],heuristic:null,
                    contextState:"pool_unavailable",predictionBundle:null};
        throw legacy.reason;
    }

    function render(panel, data) {
        const section = (title, readings, empty, evidence = null) => {
            const box = document.createElement("section");
            const heading = document.createElement("h3");
            heading.textContent = title;
            box.append(heading);
            for (const reading of readings) {
                const item = document.createElement("p");
                if (window.aawPublicPos) {
                    window.aawPublicPos.appendReading(item, reading, evidence);
                } else {
                    item.textContent = [reading.lemma, reading.root, reading.pos || reading.category].filter(Boolean).join(" · ");
                }
                const parts = typeof reading.root === "string" ? reading.root.split("@") : [];
                const tags = typeof reading.pos === "string" ? reading.pos.split("@") : [];
                const lookups = !reading.key && parts.length === tags.length ? parts.filter((root, i) =>
                    /^[\u0621-\u064A\u064B-\u065F\u0670]{2,12}$/.test(root) && /^(ism|f3l|adj)/.test(tags[i])) : [];
                for (const root of new Set(lookups)) {
                    const lookup = document.createElement("a");
                    lookup.href = "./dictionary.html?root=" + encodeURIComponent(root);
                    lookup.textContent = "Lisān: " + root;
                    item.append(" ", lookup);
                }
                if (reading.rule) {
                    const rule = document.createElement("small");
                    rule.textContent = reading.rule;
                    item.append(rule);
                }
                box.append(item);
            }
            if (!readings.length) {
                const note = document.createElement("p");
                note.textContent = empty;
                box.append(note);
            }
            panel.append(box);
            return box;
        };
        if (data.audit) {
            const {ordinal,surface,after,state,focus,note,page,line,c,parts}=data.audit;
            const [lemma,root,pos]=after, key=focus==="name";
            const titles={hold:"Open question",part:"Part of a joined word",span:"Analysis of the whole span",bracket:"Bracketed by the editor",extra:"Absent from this print",split:"Two words under one ID",keep:"Note on the existing analysis",supply:"Provisional analysis of a gap",revise:"Provisional contextual revision"};
            const readings = state==="split" && Array.isArray(parts)
                ? parts.map(([lemma,root,pos])=>({lemma,root,pos}))
                : after.length ? [{lemma,root,pos,key}] : [];
            const box=section(c.name+" · "+c.release+" · "+titles[state]+" · p. "+page+(line?", l. "+line:""),readings,"No new analysis assigned.");
            box.className=readings.length?"lisan-analysis":"lisan-review";
            const p=document.createElement("p"), link=document.createElement("a");
            p.lang="ar";p.dir="rtl";p.textContent=note;
            link.href="./"+c.file+"?token="+ordinal;
            link.textContent="Review in context · "+surface;
            box.append(p,link);
            if(key)box.append(document.createTextNode(" · For foreign names the root field is a lookup key."));
        } else if (data.auditUnavailable) {
            section(data.auditUnavailable.name+" · "+data.auditUnavailable.release,[],"The contextual layer could not be verified. Earlier records follow.");
        }
        if (data.lisanHold || Object.hasOwn(releases,data.lisan?.edition)) {
            const entry=data.lisanHold||data.lisan;
            const [lemma,root,pos]=entry.after||[];
            const title=entry.after?(["L03.33","L03.34","L03.35","L03.36","L03.37","L03.38","L03.39","L03.40","L03.41","L03.42","L03.43","L03.44"].includes(entry.edition)?"Provisional reading · machine assisted":entry.edition!=="L03.2"?"Provisional reading · contextual":"Provisional reading · rule-based"):"Open question";
            const key=entry.rule==="Letter"||["139","180","217","267","273l","328","329","329m","356","398","398v","401","423","431m","432w","434","439","443","443f","446","481","485","493n","494","504","507r","523","526","530","542","546p","554","575","575u","575a","576r","250q","621l","626","635","635b","635q","635m","635s","636","676","677","683","690","365k","750","783","783h","787","795","795k","833h","846","850w","860","875","892n","893k","958","1001","1031r","1042","1069","1077k","1090","1131n","1158m","1170q","1184","1187p","1232","1307","1326","1334","1336t","1349h","1351","1351g","1351t","1356","1406","1406i","1406b","1411","1411b","1419","1434","1437","1437g","1437t","1466n","1492","1530","1551n","1576d","1580","1593","1598h","1576r","1613k","1653t","1667h","1674h","1703","1744","1746","1813","1814","1839","1839d","1839p","1857h","1881h","1898r","1909","1920","1921","1929","1936h","1967","1984","2002","2004s","2027","2039k","2072h","2090h","2100f","2147h","2155","2171q","2171h","2200h","250r","635r","2202","2251","2251c","2251m","2251p","2261","2272","2298","1891r","1898r","2330w","2341","2351","2358","2381","2416r","2468f","2469","2469d","2469m","2495","2503","2535","2544","2569w","2571h","2587","2623","2729h","2745","2769","2786","2792","2262r","2835","2836","2836s","2848","2848u","2964c","2981","3022b"].includes(entry.rule)||/ismprs|ismlqb|ismnsb|ismtrb|ismreg/.test(pos||"");
            const box=section("Lisān al-ʿArab · "+entry.edition+" · "+title,entry.after?[{lemma,root,pos,key}]:[],"No new reading assigned.");
            box.className=entry.after?"lisan-analysis":"lisan-review";
            if(key)box.append(document.createTextNode("The root field holds a lookup key for this name, letter or cited form."));
            const note=document.createElement("p");
            note.lang="ar";note.dir="rtl";note.textContent=entry.reason;
            const link=document.createElement("a");
            link.href=("./lisan-3"+entry.edition.split(".")[1]+".html?token=")+entry.ordinal;
            link.textContent="See this occurrence · "+entry.surface;
            box.append(note,link);
        } else if (data.lisan) {
            const entry=data.lisan;
            const [lemma,root,pos]=entry.after;
            const box=section("Lisān al-ʿArab · L03.1 · Contextual reading",[{lemma,root,pos}],"");
            box.className="lisan-analysis";
            const reason=document.createElement("p");
            reason.dir="rtl";
            reason.lang="ar";
            reason.textContent=entry.reason;
            const verse=document.createElement("a");
            verse.href=entry.report?"./dictionary.html?root=حديث":"./mushaf-24.html?token="+entry.quran_ordinal;
            verse.textContent=entry.report?"Lisān · حدث · line 32716":"Q "+entry.ref+" · L02.24";
            const evidence=document.createElement("a");
            evidence.href="./dictionary.html?"+(entry.report?"view=hadith&":"")+"token="+entry.ordinal;
            evidence.textContent=entry.report?"See the construction":"Compare readings · "+entry.article;
            box.append(reason,verse," · ",evidence);
        } else if (data.lisanUnavailable) {
            section("Lisān al-ʿArab · L03",[],"The contextual layer could not be verified. Earlier records follow.");
        }
        if (data.phase1 && !data.lisan && !data.lisanHold) {
            const states = {
                selected: "",
                unresolved: "No contextual reading selected in AAW2 v4.",
                not_in_phase1: "This work is not yet included in AAW2 v4 Phase I. Earlier analysis is shown below.",
                unavailable: "AAW2 v4 could not be loaded. Earlier analysis is shown below; do not mistake it for v4."
            };
            const joint = data.phase1.classification?.span;
            const reading = joint ? [{lemma:joint.reading[0],root:joint.reading[1],pos:joint.reading[2]}] :
                data.phase1.state === "selected" ? [data.phase1.reading] : [];
            const revised = data.phase1.version === "4.0-phase1+L02.24";
            const edit = data.phase1.patch || data.phase1.classification;
            const la = edit?.id === "L02.9" ? edit.evidence : null;
            const ranked = ["L02.11","L02.12","L02.13","L02.14","L02.15","L02.16","L02.17","L02.18","L02.19","L02.20","L02.21","L02.22","L02.23","L02.24"].includes(edit?.id) ? edit.evidence : null;
            const idh = edit?.id === "L02.10" ? edit.evidence : null;
            const box = section(revised ? "AAW2 v4 — Phase I · L02.24" : "AAW2 v4 — Phase I", reading, states[data.phase1.state] || states.unavailable, ranked || idh || la);
            box.className = "phase1-analysis";
            const note = document.createElement("small");
            note.textContent = "Automatically selected contextual reading; not manually validated.";
            if (data.phase1.state === "selected") box.append(note);
            if (data.phase1.review?.id === "L02.16") {
                const r = data.phase1.review;
                note.dir = "ltr";
                note.textContent = "L02.16 · Open review · Q " + r.ref + " · " + r.reading + ". ";
                const link = document.createElement("a");
                link.href = "mushaf-18.html?token=" + r.ordinal;
                link.textContent = "See the alternatives";
                note.append(link);
                if (!note.isConnected) box.append(note);
            } else if (data.phase1.review) {
                note.textContent = data.phase1.review.id + " left this reading unchanged for review (" + data.phase1.review.reason + ").";
            }
            if (edit) {
                if (ranked || idh || la || edit.id === "L02.8" || edit.id === "L02.7") {
                    const e = edit.evidence;
                    const particle = edit.id === "L02.8";
                    const labels = ranked ? {[e.role]:e.label, [e.alternative]:e.alternativeLabel} : idh ? {
                        IDH:"إِذْ الزمانية", TIME:"إِذَا الزمنية المحضة", COND:"إِذَا الشرطية غير الجازمة",
                        SUR:"إِذَا الفجائية", ANS:"إِذًا الجوابية", CAUSE:"إِذْ التعليلية"
                    } : la ? {
                        PRO:e.reason === "prayer" ? "لَا الدعائية" : "لَا الناهية",
                        NEG:"لَا النافية", JINS:"لَا النافية للجنس", OATH:"لَا مع القَسَم",
                        REBUT:"لَا للردّ"
                    } : particle ? {
                        ACC:"إِنَّ الناسخة", COND:"إِنْ الشرطية", NEG:"إِنْ النافية",
                        LIGHT:"إِنْ المخففة من الثقيلة", EXTRA:"إِنْ الزائدة"
                    } : {
                        REL:"relative مَنْ (اسم موصول)", COND:"conditional مَنْ (اسم شرط)",
                        INTG:"interrogative مَنْ (اسم استفهام)", V:"the perfect verb مَنَّ (منن)"
                    };
                    note.dir = "ltr";
                    note.textContent = data.phase1.classification
                        ? (joint ? "L02.24 reads إل and ياسين together as " : ranked ? edit.id + " retains " : idh ? "L02.10 retains " : "L02.9 retains the negative tag and identifies ") +
                          labels[e.role] + ". " + e.explanation
                        : edit.id + (edit.origin === "supplement"
                        ? " supplies " + labels[e.role] + " because the original candidates lack this reading. "
                        : " selected " + labels[e.role] + " from the original candidates. ") + e.explanation;
                    if (e.alternative) note.append(" Another possible analysis is " + labels[e.alternative] + ".");
                    const comparable = idh && ["IDH","TIME","COND"].includes(e.role) && e.comparison === "T"
                        ? "T" : la && ["JINS","OATH"].includes(e.role) ? "NEG" : e.role;
                    if (e.comparison && (ranked || e.comparison !== comparable)) note.append(" The comparison corpus uses " + e.comparison + " here.");
                    if (e.matched) note.append(" The passage matches a complete verse.");
                    if (e.shared) note.append(" Shared sequence of " + e.shared + " tokens.");
                    if (e.references.length) note.append(" Compare ");
                    e.references.forEach((ref,i) => {
                        if (i) note.append(i === e.references.length - 1 ? " and " : ", ");
                        const link = document.createElement("a");
                        link.href = "https://corpus.quran.com/wordmorphology.jsp?location=(" + ref + ")";
                        link.target = "_blank";
                        link.rel = "noopener noreferrer";
                        link.textContent = "QAC " + ref;
                        note.append(link);
                    });
                    if (e.references.length) note.append(".");
                } else if (edit.id === "L02.6") {
                    const meaning = {
                        "imperfect": "the imperfect of جَرَى",
                        "perfect": "وَجَرَيْنَ, the feminine plural perfect of جَرَى with وَ",
                        "iv": "the transitive imperfect of أَجْرَى",
                        "iv.passive": edit.basis.includes("al-Ṭabarī")
                            ? "تُجْرَى, the hypothetical passive discussed by al-Ṭabarī"
                            : "the passive of أَجْرَى",
                        "purpose": "the lām of purpose (لام التعليل) with the subjunctive تَجْرِيَ",
                        "emphatic": "emphatic لَـ after إنّ with تَجْرِي",
                        "emphatic.iv": "emphatic لَـ after إنّ with transitive تُجْرِي"
                    }[edit.form];
                    note.textContent = edit.origin === "supplement"
                        ? "L02.6 supplies " + meaning + ". This combination was absent from the original candidates."
                        : "L02.6 selected " + meaning + " from the original candidates.";
                } else if (edit.id === "L02.5") {
                    const reason = {
                        "haqq.noun": "the noun حَقّ with the definite article",
                        "haqq.adjective": edit.basis.includes("variant")
                            ? "the adjective حَقّ in a reported variant reading"
                            : "the adjective حَقّ with the definite article",
                        "huqq": "the noun حُقّ meaning a small container",
                        "lahiqa": edit.basis.includes("imperfect")
                            ? "the first-person imperfect of لَحِقَ"
                            : "a command from لَحِقَ meaning to join or catch up",
                        "alhaqa": "the causative verb أَلْحَقَ"
                    }[edit.form];
                    note.textContent = edit.form === "haqq.emphatic"
                        ? "L02.5 supplies the emphatic لَـ after إنّ in لَلْحَقُّ. The original pool lacks this reading."
                        : "L02.5 selected " + reason + ". This reading was in the original candidate list.";
                } else if (edit.id === "L02.4") {
                    note.textContent = edit.form === "lillah.emphatic"
                        ? "L02.4 supplies the emphatic لَـ before الله in this passage. The original pool lacks this reading."
                        : "L02.4 selected the preposition لِـ and the divine name الله from the native candidates.";
                } else if (edit.id === "L02.3") {
                    const reason = {
                        "kull": "the quantifier كُلّ",
                        "kall.burden": "the noun كَلّ (a burden)",
                        "kalla.particle": "the particle كَلَّا",
                        "akala.imperative": "the dual command كُلَا from أَكَلَ",
                        "wukkila.verb": "the passive verb وُكِّلَ",
                        "wakkala.verb": "the verb وَكَّلَ"
                    }[edit.form];
                    const label = edit.basis === "Q 4:91, temporal كل ما" ? "the temporal use of كُلّ in كُلَّ مَا" : reason;
                    note.textContent = edit.origin === "supplement"
                        ? "L02.3 supplied " + label + " separately. The original pool lacks the exact analysis."
                        : "L02.3 selected " + label + " from the native candidates.";
                } else if (edit.id === "L02.2") {
                    note.textContent = edit.origin === "supplement"
                        ? "L02.2 supplied this reading separately. The original pool lacks the exact analysis."
                        : edit.form === "rubb.particle"
                        ? "L02.2 selected the particle رُبَّ from the native candidates."
                        : "L02.2 selected the noun رَبّ from the native candidates.";
                } else {
                    note.textContent = edit.form === "dhu.gen"
                    ? "L02.1 reads the preposition لِـ with ذي in a genitive construction. This reading is supplied separately."
                    : edit.origin === "native"
                    ? "L02.1 selected this relative pronoun from the original AAW2 candidates."
                    : "L02.1 supplied this relative pronoun outside the native candidate list.";
                }
                if (data.phase1.patch) {
                    const prior = document.createElement("details");
                    const summary = document.createElement("summary");
                    summary.textContent = "Original v4 selection";
                    prior.append(summary);
                    const row = document.createElement("p");
                    if (edit.original && window.aawPublicPos) window.aawPublicPos.appendReading(row, edit.original);
                    else row.textContent = edit.original ? Object.values(edit.original).filter(Boolean).join(" · ")
                        : "No contextual reading was selected.";
                    prior.append(row);
                    box.append(prior);
                }
            }
        }
        if (data.legacyUnavailable) {
            section("Earlier analysis", [], "Earlier analysis could not be loaded.");
            return;
        }
        const form = data.form || data.preference;
        section(data.form ? "Earlier form-based analysis" : data.preference ? "Earlier form-based preference (provisional)" : "Earlier form-based analysis",
                form ? [form] : [], "No form-based reading stored");
        section("Earlier contextual analysis", data.suggestions, states[data.contextState] || "Contextual analysis unavailable").className = "contextual-analysis-status";
        if (data.heuristic) section("Earlier heuristic suggestion (unreviewed)", [data.heuristic], "");
    }

    window.aawPublicAnalysis = {read, render};
})();
