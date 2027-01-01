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

    const auditWorks = {"openiti_a89f23c872e41e220a1259be":{"path":"./analysis-galen/L04.2/","sha":"07991de20d399d6cb3d4c7f8c25b920513201bda699f4ec579971780bc6d3e70","full":"0cada2a64096903d7402eda5eb9e5afbd0ada8cb021ed9f19f5d1eafb8b30edc","name":"Galen","id":"openiti_a89f23c872e41e220a1259be","source":"12d12f2a96d09d17b3deef3bc01ef7cf949f799532047edecb3d840af0575f2b","release":"L04.2","file":"galen-402.html"},"openiti_c7e612684bcaa4326bb73f45":{"path":"./analysis-jahiz/L05.7/","sha":"ff0a841ec3baa4c4021983c9a5555eaa1b83f067ccf182df005b093696684333","full":"a8ccc5de0eed9fc1e3b8b4f93f45b0db06907b5cd5b7a45621900a1eec128c48","name":"al-Jāḥiẓ","id":"openiti_c7e612684bcaa4326bb73f45","source":"4862a147860fec1be95f82bc1d1495da6e5d71ef254d2a67ff67651f437a573a","release":"L05.7","file":"jahiz-507.html"},"openiti_54f6feff22f084f239402d60":{"path":"./analysis-nabidh/L06.2/","sha":"ca334ca3154c8c477e9b7350a5ed119acb10289cef45be490b3c7afcb96db0d4","full":"ba068fbbc3da4a018517d92e1efb5581bf181f59772cf2f32ec7a823d0d1b38b","name":"al-Jāḥiẓ","id":"openiti_54f6feff22f084f239402d60","source":"eeafa2f937dcd362b3494835a65ffb51b2d4f07601decb962948d5aab917ca2d","release":"L06.2","file":"nabidh-602.html"},"openiti_d169632c7908e4d097de6236":{"path":"./analysis-mughannin/L07.1/","sha":"a756d989ae6067994e318a184f6d3f4598cdca418820eb9a65aec60aaa98af3f","full":"520518569d60ac0fadd4e747aebcaae2f2a24d0b2e3232868aa220547c6f86d3","name":"al-Jāḥiẓ","id":"openiti_d169632c7908e4d097de6236","source":"c290d65dc913e0db80551f149ce2c0fcbcd1667627757b86b9cf1f536f95fd2a","release":"L07.1","file":"mughannin-701.html"},"openiti_86b2dadffd39ce699f87b478":{"path":"./analysis-nisa/L08.1/","sha":"1236e6850a0f3246ae1e9b59e38c7ac47aa80de0b6a48309ddc7e9e93e549df7","full":"f838033753ea8f6e66aa080d8d812b18f12c34e9df602c26d083b3a7ec989fe1","name":"al-Jāḥiẓ","id":"openiti_86b2dadffd39ce699f87b478","source":"06534c9c74ae2b5844c21b1c5455905831e7e127fb6e8b57567ae5047be56baa","release":"L08.1","file":"nisa-801.html"},"openiti_9ec7fde7847e2039baf17241":{"path":"./analysis-turk/L09.1/","sha":"54afe4436df4aa6b50c75241c92c81eed8e6ebacbcce9a59567926be4cdacbf8","full":"491edaf936e75cac15953e5e4ff4e04cd092ebe29b33c63cace0e72702b3acf3","name":"al-Jāḥiẓ","id":"openiti_9ec7fde7847e2039baf17241","source":"eb55cc727878d3bc8f56dec375fbba6b3ba91d18bb240a14c7aaf36f795a49f9","release":"L09.1","file":"turk-901.html"},"openiti_6a9c519e0cb291cdc1cd3a22":{"path":"./analysis-hujaj/L10.2/","sha":"e0aaaa8fb651bc985780b012fc67244138abdd47b31894668397dc1042a72c4e","full":"60dd592d9212da4933176ca046267b6036a82bed93f1e01d4f1f3cb41e6ac41a","name":"al-Jāḥiẓ","id":"openiti_6a9c519e0cb291cdc1cd3a22","source":"b06021433c6caf0d505eef0a8d03b6ac125f61398801ee15e262a9de5e0cc64c","release":"L10.2","file":"hujaj-1002.html"},"openiti_b33492869f31a33edb4f736f":{"path":"./analysis-khalq/L11.1/","sha":"a8da587700deb687ec4174681ec16491d93480efdc87947e816d096396481f77","full":"35b1ff91fe93f9af1301e6dc8ba1bdc14dbdfadba1accfce3e09c3dc89ad2067","name":"al-Jāḥiẓ","id":"openiti_b33492869f31a33edb4f736f","source":"586afe592d073ec171ec2317d51970854a5926d3383e4bf9ce3c921e769c4827","release":"L11.1","file":"khalq-1101.html"},"openiti_a7af071b65e2aa41c7460550":{"path":"./analysis-radd/L12.1/","sha":"7a916219066dd89a23cb8ef0b00b25078c10b648ee94eaba807935fd9717ac8d","full":"9bfae233d4dd37edbc49d8666151100e39866496c2874eee7cb4459d62c01883","name":"al-Jāḥiẓ","id":"openiti_a7af071b65e2aa41c7460550","source":"da5262f155fb1fb584df2b1f22b153778fe7d713af8f6489f8b9bfa6f427591a","release":"L12.1","file":"radd-1201.html"},"openiti_49b3f584443beae210f102b0":{"path":"./analysis-mushabbiha/L13.1/","sha":"b152c9a3915a080ddc2a257e4f1a5826b32d404144fcf599f591d838e88e243d","full":"f57cf79438b6b074f8218d396770b5b9145341c39f5648fc8d916597ab1b559d","name":"al-Jāḥiẓ","id":"openiti_49b3f584443beae210f102b0","source":"776c321966d50e9b0888a93cd0a6985a276061e26c0a44a14dac7441927b2489","release":"L13.1","file":"mushabbiha-1301.html"},"openiti_e96fd32bb3c9c43a92a2c4e4":{"path":"./analysis-uthmaniyya/L14.1/","sha":"4895e0bbea3c94a7c4664cfe7457abc5521199a4ee297d384a0ae0d7d4279543","full":"08fd9fb42d6a85e5521e6fe5c1878366d3010aa356da30bb7f7086b9ce21cd6b","name":"al-Jāḥiẓ","id":"openiti_e96fd32bb3c9c43a92a2c4e4","source":"2d6155a1da39b6769e2704bf031d9fc00b0af12279ca6ed7db90f5d30244635f","release":"L14.1","file":"uthmaniyya-1401.html"},"openiti_107bffd331d92990c58460ba":{"path":"./analysis-marifa/L15.1/","sha":"60747373249ccf14903502199126ee2ecb1cc3398583412d81dcc3a6efb798c8","full":"cf8e75e600e3ab96495fca5f4f694911fa188d8433ac70e938f2eae11b5c172e","name":"al-Jāḥiẓ","id":"openiti_107bffd331d92990c58460ba","source":"89768479f4daee8de395fcf898fcd303be7a905d869ed76c366737530ff8a6e6","release":"L15.1","file":"marifa-1501.html"},"openiti_0eac855564e28dbc59a47e3f":{"path":"./analysis-maad/L16.1/","sha":"a3d7fd90e3a37777d8163805213d075b1bfaf23f6edd22452a3583e719f318cb","full":"406578661e28a88fb747ebc1adf80ea951c371c2b7addf12579b1c4deebf2db8","name":"al-Jāḥiẓ","id":"openiti_0eac855564e28dbc59a47e3f","source":"2d0de75f0929e050aa8d11140f8273030bcee38913fb0d14d0c394d328df57ec","release":"L16.1","file":"maad-1601.html"},"openiti_ac441288a6297ccd543af87e":{"path":"./analysis-jadd/L17.1/","sha":"a30f8229c7475230e16a70101d7fbca659fe7bfadba188f86218c05ad5a6f90a","full":"9878c835f6eaa7decfb09907bb3752e3890a2cf32a3c4eccbafa471a724fc026","name":"al-Jāḥiẓ","id":"openiti_ac441288a6297ccd543af87e","source":"d271d17f22a4f12d2b8db1e5dc5d3e47103f569958deee30301e6285bf824733","release":"L17.1","file":"jadd-1701.html"},"openiti_52a3f1a5fdf0720c48bc0e40":{"path":"./analysis-wukala/L18.1/","sha":"fe0e52015098c8d9fcc2395b3d2fdb7f0dbc94e2fe2092f04e7d1ed5cb12de68","full":"7f731487a2e910e5b37ee87acc62d879a39d23d12bc6a76fbed5519f1fff76eb","name":"al-Jāḥiẓ","id":"openiti_52a3f1a5fdf0720c48bc0e40","source":"9ccffb708e3c8f066bfc3b20846d44b3779149f2df3a9ed9b0bad718c6a4222c","release":"L18.1","file":"wukala-1801.html"},"openiti_09106f4123176601632b9832":{"path":"./analysis-awtan/L19.1/","sha":"02c1f36fd8d26ee189748abe31fd9bdc4d563eaccb059097cd1317e000ca2506","full":"8abb543b0c2c511878655cf3debbde86958d6f9aa20e8ddc448d643e25a3d8ed","name":"al-Awṭān wa-l-buldān · anonymous abridgement","baseline":"legacy","predictions":"6376ed66e236fa8a9181222e446a63b9e8d13c8873c6660b914de7776ff4bacc","version":"AAW2-legacy","id":"openiti_09106f4123176601632b9832","source":"4c55a8f74c22830e2724e2d0d005bb24e30969fe846d37159ad14b63f28793d9","release":"L19.1","file":"awtan-1901.html"},"openiti_cfcd201dbf8f845b9163efa5":{"path":"./analysis-balagha/L20.1/","sha":"8815f58092bafd1addce9454cdc9e7a365356e80bb277db6e1326e1e537a9e3a","full":"aae81764e307e6b89d65dff467f1f5bfff09b3712384238d04e8e795a3e594c5","name":"al-Jāḥiẓ","id":"openiti_cfcd201dbf8f845b9163efa5","source":"734fa7aecc0902056cf121ce1ad2219c8ddad2181ce5afd211f2c38058d0a7b1","release":"L20.1","file":"balagha-2001.html"},"openiti_c0c977529fad6e70f1cb7668":{"path":"./analysis-batn/L21.1/","sha":"96d0337486e151237a4bf3495862f0831b9d31168926a21afdd21083d0c4efe9","full":"d22ecbefa449ca1f980b7d4f50b0b061917078a214e3e9371080289df64e2569","name":"al-Jāḥiẓ","id":"openiti_c0c977529fad6e70f1cb7668","source":"73b027edd3762e49c12e4d5d7e129e5d15082327abaf28648a6af9685d20088b","release":"L21.1","file":"batn-2101.html"},"openiti_abfb5dfd220e290092c3a5c2":{"path":"./analysis-nubl/L22.1/","sha":"6f72e998152c672f35e7c2038bbe1889a414d44857dfc13eb3d7f27b2de7b050","full":"f713e33bcb9c358cdbd7516e2a8507e30d347fa495384b5db3258d889627876d","name":"al-Jāḥiẓ","id":"openiti_abfb5dfd220e290092c3a5c2","source":"971ae39efece1012aaeec9ecf48bb61aca4addb6d9740a17808cac89ed25881f","release":"L22.1","file":"nubl-2201.html"},"openiti_27222f76e4eeeaf86948e505":{"path":"./analysis-batch50/L23.1/","sha":"743995405f58710d3a84d08c058a86d4e60e913191d7c77f2adf3807e4ca30eb","full":"743995405f58710d3a84d08c058a86d4e60e913191d7c77f2adf3807e4ca30eb","name":"الجاحظ","id":"openiti_27222f76e4eeeaf86948e505","source":"31e16121d2e6e0c7ac7cbb764fb1d70861881fab2ed867d35e5d225ee89eb3a3","release":"L23.1","file":"audit50.html?work=1","series":true},"openiti_2aea49e62bf665817a88f420":{"path":"./analysis-batch50/L24.1/","sha":"e2d29f28ecee0d6f91676c36107f71333743df0d9bc34d624cba69698cd11c89","full":"e2d29f28ecee0d6f91676c36107f71333743df0d9bc34d624cba69698cd11c89","name":"الجاحظ","id":"openiti_2aea49e62bf665817a88f420","source":"2dd16a732113753acb00761f198caed50b919f3e45ad172cd6fdb4cfa3ec693a","release":"L24.1","file":"audit50.html?work=2","series":true},"openiti_5cf4cef606d517f450c41cfe":{"path":"./analysis-batch50/L25.1/","sha":"cdfb7ed5eb1eaa2c39b95e98832c279c17472cd7fc5d55d85c80d3d19e37c824","full":"cdfb7ed5eb1eaa2c39b95e98832c279c17472cd7fc5d55d85c80d3d19e37c824","name":"الجاحظ","id":"openiti_5cf4cef606d517f450c41cfe","source":"bed019c450e46e2a41c079d30aed6cfc929681c098a4c83ecdcd5e08cfb72f74","release":"L25.1","file":"audit50.html?work=3","series":true},"openiti_2ed7c8d9416db337200c60a9":{"path":"./analysis-batch50/L26.1/","sha":"1b7cfb4d2d4f7f78ec683769a3ecd92dedaf6db5fcb3135049180dedbc967a61","full":"1b7cfb4d2d4f7f78ec683769a3ecd92dedaf6db5fcb3135049180dedbc967a61","name":"الجاحظ","id":"openiti_2ed7c8d9416db337200c60a9","source":"adbd5a23d34d3a7da2b10482652b326f4b4cd17b36785947bc126ea50605a7a4","release":"L26.1","file":"audit50.html?work=4","series":true},"openiti_8005321b4d9f242d4cdcfae0":{"path":"./analysis-batch50/L27.1/","sha":"8c482304021fdbcfb460247833342f12049b5a6e713be56f226b544f422c4578","full":"8c482304021fdbcfb460247833342f12049b5a6e713be56f226b544f422c4578","name":"الجاحظ","id":"openiti_8005321b4d9f242d4cdcfae0","source":"e12cfb70da8c1a8a805262a82376b8b2e48439869d77854069c0cb76510781a9","release":"L27.1","file":"audit50.html?work=5","series":true},"openiti_a710cd2378de4217bd9e80d7":{"path":"./analysis-batch50/L28.1/","sha":"68579dee147802f9a6433c3e60fdda6fb6d7ffd63bdaa90dcfae5bb93798cb20","full":"68579dee147802f9a6433c3e60fdda6fb6d7ffd63bdaa90dcfae5bb93798cb20","name":"الجاحظ","id":"openiti_a710cd2378de4217bd9e80d7","source":"1af89e3ce491fe885a1f505be7248b9b1d712b8bafa26178fa70cac0a38252eb","release":"L28.1","file":"audit50.html?work=6","series":true},"openiti_43d31d26c9f711520a735efc":{"path":"./analysis-batch50/L29.1/","sha":"b0e396db77e379b005afecd343d97358fca3086b6c9aa064f1678e61938bb96f","full":"b0e396db77e379b005afecd343d97358fca3086b6c9aa064f1678e61938bb96f","name":"الجاحظ","id":"openiti_43d31d26c9f711520a735efc","source":"b97a7756276cfb5a8258e6f37b2173b3c8987a6a6e8dafdc009886ee259f1d96","release":"L29.1","file":"audit50.html?work=7","series":true},"openiti_fb11b369b1c689f1940d29f0":{"path":"./analysis-batch50/L30.1/","sha":"fa366718f0ba324dce07fd18ec7858898a1175a52202f719d648c4bb47b71cbd","full":"fa366718f0ba324dce07fd18ec7858898a1175a52202f719d648c4bb47b71cbd","name":"الجاحظ","id":"openiti_fb11b369b1c689f1940d29f0","source":"2d573705122c8db61aaee80db14ffd3c41b69c86a008c2b4f867edc600ba3be8","release":"L30.1","file":"audit50.html?work=8","series":true},"openiti_53bbb2c76d87d0d0eabb1489":{"path":"./analysis-batch50/L31.1/","sha":"34f6cbe2f8033c7e5dcc4e61b9dee57f567fc7d7125eeb9076b1604af3fbed8f","full":"34f6cbe2f8033c7e5dcc4e61b9dee57f567fc7d7125eeb9076b1604af3fbed8f","name":"الجاحظ","id":"openiti_53bbb2c76d87d0d0eabb1489","source":"ef75ea9d795765271b4c4fa8ca8f7273de6affd67c04cf7965133306f711b708","release":"L31.1","file":"audit50.html?work=9","series":true},"openiti_2fb728b0a00be23b34a76a06":{"path":"./analysis-batch50/L32.1/","sha":"bc65849beca1c347e757135646ea0c31a174fa37a4db88595980457dbb6167b1","full":"bc65849beca1c347e757135646ea0c31a174fa37a4db88595980457dbb6167b1","name":"الجاحظ","id":"openiti_2fb728b0a00be23b34a76a06","source":"29af27b10003e7c6d0c34b146d8649dff24f552707173b50e8a4b55401ec430a","release":"L32.1","file":"audit50.html?work=10","series":true},"openiti_a3060f47bd0c067a819c305f":{"path":"./analysis-batch50/L33.1/","sha":"f75a22edd819ae7c9b43ac9bad8f79810f9aa46d704a9dd07b7fb4bd491c513d","full":"f75a22edd819ae7c9b43ac9bad8f79810f9aa46d704a9dd07b7fb4bd491c513d","name":"الجاحظ","id":"openiti_a3060f47bd0c067a819c305f","source":"f5116863f2823280309146f4c04d09593d5ec567ea9dfd3d439e08c9f11f1c86","release":"L33.1","file":"audit50.html?work=11","series":true},"openiti_3387cbe29d6b0b2aebac7c25":{"path":"./analysis-batch50/L34.1/","sha":"86188c69df1947d73918d9e381c9cc241be69201cbc1561114352deb73c031db","full":"86188c69df1947d73918d9e381c9cc241be69201cbc1561114352deb73c031db","name":"الجاحظ","id":"openiti_3387cbe29d6b0b2aebac7c25","source":"b92d62875f7707a903086de6a9f7f0ca500187bbbc1c66c3dea3a638275b47fd","release":"L34.1","file":"audit50.html?work=12","series":true},"openiti_054be8cd578b36c4cbb95574":{"path":"./analysis-batch50/L35.1/","sha":"fdf7cdb021954d1ef5d36359d4176a855f1086c945ae35df82bb572155f31f61","full":"fdf7cdb021954d1ef5d36359d4176a855f1086c945ae35df82bb572155f31f61","name":"الجاحظ","id":"openiti_054be8cd578b36c4cbb95574","source":"13d1fdbbc61b52fffe43331e61e7b1ba848d142be7c39480a56dbe7aa5250924","release":"L35.1","file":"audit50.html?work=13","series":true},"openiti_0f56ec0f3e0c457b3d524593":{"path":"./analysis-batch50/L36.1/","sha":"84d2cf90fadf1c97e9fcd4fe895ead8c89a27be9609e682db95a2245a9263433","full":"84d2cf90fadf1c97e9fcd4fe895ead8c89a27be9609e682db95a2245a9263433","name":"الجاحظ","id":"openiti_0f56ec0f3e0c457b3d524593","source":"30eeee02b6fd57a59c7f98f1e5875d5fbb97ebb38ed3521d4abe5ca7a23fdba9","release":"L36.1","file":"audit50.html?work=14","series":true},"openiti_93757870f73d007355cb10e1":{"path":"./analysis-batch50/L37.1/","sha":"3e336747320f4e9e8a1d95ecce90ffb112a9c18a440f9f2b28f1519abb375dbf","full":"3e336747320f4e9e8a1d95ecce90ffb112a9c18a440f9f2b28f1519abb375dbf","name":"الجاحظ","id":"openiti_93757870f73d007355cb10e1","source":"ccab77ab1e3c4feeafdf8c61bbcdaf10ab4632d229d933b8f80be7c934bce409","release":"L37.1","file":"audit50.html?work=15","series":true},"openiti_0d620d55c38e5d242a13a13e":{"path":"./analysis-batch50/L38.1/","sha":"0091509ea83fed2cdd95ef6478f67c44dca81c6b01532303443fe189a75a356e","full":"0091509ea83fed2cdd95ef6478f67c44dca81c6b01532303443fe189a75a356e","name":"الجاحظ","id":"openiti_0d620d55c38e5d242a13a13e","source":"f54689257b286218554f6fe572a1b01fa82b3bb9fa5a1b42960f1b97f3fc7ef3","release":"L38.1","file":"audit50.html?work=16","series":true},"openiti_64f81d683f4a26bca4ed3ccf":{"path":"./analysis-batch50/L39.1/","sha":"508f6588af77fa356d5bc8e7b9d7d48e36a7463f2d9679fcff84ac8944527298","full":"508f6588af77fa356d5bc8e7b9d7d48e36a7463f2d9679fcff84ac8944527298","name":"الجاحظ","id":"openiti_64f81d683f4a26bca4ed3ccf","source":"13a886e8c9269b186fe49ca9f15e89d39da69095293b3b2a8ee9160b27c53c60","release":"L39.1","file":"audit50.html?work=17","series":true},"openiti_3b8e4c91b7b30afe4ad1cd31":{"path":"./analysis-batch50/L40.1/","sha":"091c8c891b592a5881f1a392e0746cbc15e018c6a9cd447968433a36a9567211","full":"091c8c891b592a5881f1a392e0746cbc15e018c6a9cd447968433a36a9567211","name":"الجاحظ","id":"openiti_3b8e4c91b7b30afe4ad1cd31","source":"28125bb4e7b89e5ed716cbbb2e8ec310bc0ad55ab721c2a89161c787db679052","release":"L40.1","file":"audit50.html?work=18","series":true},"openiti_673eb8b90ad3bf1ca1bc244f":{"path":"./analysis-batch50/L41.1/","sha":"93c5dda2c25657b1e9979589c1c3d61869a7ced3e00305b3896dfa3dcdcf1391","full":"93c5dda2c25657b1e9979589c1c3d61869a7ced3e00305b3896dfa3dcdcf1391","name":"الجاحظ","id":"openiti_673eb8b90ad3bf1ca1bc244f","source":"a06b794a4622f2646e1521b591bf88f780c4db10c61fbe39d154cc9aabcce1ca","release":"L41.1","file":"audit50.html?work=19","series":true},"openiti_93108ea89dc01ac17a030d30":{"path":"./analysis-batch50/L42.1/","sha":"aa3867df5cd921401ab825322eeaf02ebcf92bbb769d5cfe0e5ed8e104131616","full":"aa3867df5cd921401ab825322eeaf02ebcf92bbb769d5cfe0e5ed8e104131616","name":"الجاحظ","id":"openiti_93108ea89dc01ac17a030d30","source":"a863f27b0206ee926aacce54913f22b24fd93d615707badf910f27ce3feebdb7","release":"L42.1","file":"audit50.html?work=20","series":true},"openiti_b62abd82394c554f94d7bf33":{"path":"./analysis-batch50/L43.1/","sha":"e9afbc32907285bc0d8c96bece811eec92c2e6517d04182cb8b6c28415286756","full":"e9afbc32907285bc0d8c96bece811eec92c2e6517d04182cb8b6c28415286756","name":"الجاحظ","id":"openiti_b62abd82394c554f94d7bf33","source":"fa66fd8943c4386a444937a1fcc9a1de0e9ebcacdf02313198071fad60099b58","release":"L43.1","file":"audit50.html?work=21","series":true},"openiti_b3a620df761b4b05bcd04f91":{"path":"./analysis-batch50/L44.1/","sha":"7c6513635f8b99cf9d5498c9eff850ff1273d7a6ce9b8f63944a15825d693d88","full":"7c6513635f8b99cf9d5498c9eff850ff1273d7a6ce9b8f63944a15825d693d88","name":"الجاحظ","id":"openiti_b3a620df761b4b05bcd04f91","source":"668ac0bf013f8812555335f15b0ce406ae43a738ffd971acef28db68b729b747","release":"L44.1","file":"audit50.html?work=22","series":true},"openiti_f2ee04441585030040f67945":{"path":"./analysis-batch50/L45.1/","sha":"de1d185488757bc0bddb76f54ae5f773c57ad9330b657b79071a479c17d0c799","full":"de1d185488757bc0bddb76f54ae5f773c57ad9330b657b79071a479c17d0c799","name":"الجاحظ","id":"openiti_f2ee04441585030040f67945","source":"d5a944cb044bb05658772bab514165de5efa7295a3effb2b4c6358c8d96f6d81","release":"L45.1","file":"audit50.html?work=23","series":true},"openiti_617ad0bdfa5b3b254d1fd531":{"path":"./analysis-batch50/L46.1/","sha":"419d9a8d89c5d724bcada9269c6d9209853d5199be0547e6cbfa66a74b4e6c7d","full":"419d9a8d89c5d724bcada9269c6d9209853d5199be0547e6cbfa66a74b4e6c7d","name":"الجاحظ","id":"openiti_617ad0bdfa5b3b254d1fd531","source":"d1aa0b3518a9b3f237bba360f363a7d686771de59fce10a6a38dab352d136d1b","release":"L46.1","file":"audit50.html?work=24","series":true},"openiti_3095d298bc2f2f3e96cc1f9e":{"path":"./analysis-batch50/L47.1/","sha":"ef1aa696e11c28f8ea74047157e88f3f65bd4b93859f4e6e74cf9ec6df3e0ea7","full":"ef1aa696e11c28f8ea74047157e88f3f65bd4b93859f4e6e74cf9ec6df3e0ea7","name":"الجاحظ","id":"openiti_3095d298bc2f2f3e96cc1f9e","source":"d26641b9e6730a464720149b5dbc31fdf8eb94adeb07ca9b48edb61905be1106","release":"L47.1","file":"audit50.html?work=25","series":true},"openiti_c5b2ae3592b8cf316fcde947":{"path":"./analysis-batch50/L48.1/","sha":"155560dc8b1936d0391b6b9524cd501c6d332c1f49f4a1223c2776edc5be2ed3","full":"155560dc8b1936d0391b6b9524cd501c6d332c1f49f4a1223c2776edc5be2ed3","name":"الجاحظ","id":"openiti_c5b2ae3592b8cf316fcde947","source":"c0dcb20c30a09648f5ec82ef923d0ba4eff2c53976684e1ad3c14306183e4ea2","release":"L48.1","file":"audit50.html?work=26","series":true},"openiti_7cbdefa2c5b1cdbdb2ebeb31":{"path":"./analysis-batch50/L49.1/","sha":"b27ed9345a86d348f889c984d389e3b49e1bd124dea7eff3c1806c3fc3ddf7d6","full":"b27ed9345a86d348f889c984d389e3b49e1bd124dea7eff3c1806c3fc3ddf7d6","name":"الجاحظ","id":"openiti_7cbdefa2c5b1cdbdb2ebeb31","source":"90011d8e2dde0d4c075ec60248792e05b531b1c3af1fe57ac8417211e7b7aedf","release":"L49.1","file":"audit50.html?work=27","series":true},"openiti_c2002609b330a5081581cdec":{"path":"./analysis-batch50/L50.1/","sha":"39d4767ae79d51c5271fa8375b732d1c4bd2a63a135602ce56db2e2dbb205cfd","full":"39d4767ae79d51c5271fa8375b732d1c4bd2a63a135602ce56db2e2dbb205cfd","name":"الجاحظ","id":"openiti_c2002609b330a5081581cdec","source":"989867aad207ea19df5cbbfa5f7b03bda6c71f06b5321ca8d7c4edf96d821fc7","release":"L50.1","file":"audit50.html?work=28","series":true},"openiti_a65f0ce20ee9b422b171736f":{"path":"./analysis-batch50/L51.1/","sha":"db2c192f277622b713658d148ea183ee1d35db91a7c4140e1276ddb52bf23177","full":"db2c192f277622b713658d148ea183ee1d35db91a7c4140e1276ddb52bf23177","name":"الجاحظ","id":"openiti_a65f0ce20ee9b422b171736f","source":"88fa13345d4a6a1bc27629734d49850ee0ed0616593e413457aead00ab30e0e5","release":"L51.1","file":"audit50.html?work=29","series":true},"openiti_a0e172c9aa8ceafbcb7379b2":{"path":"./analysis-batch50/L52.1/","sha":"0e01f01e219237161fe9cd6859a915250b398fbfc5bf2a919dad930e0c9fb903","full":"0e01f01e219237161fe9cd6859a915250b398fbfc5bf2a919dad930e0c9fb903","name":"الجاحظ","id":"openiti_a0e172c9aa8ceafbcb7379b2","source":"71e8104b48425e08d32c6b6628656505c28ecc8d9f27437a68e812261c197a5b","release":"L52.1","file":"audit50.html?work=30","series":true},"openiti_8cb986f0101c24b8141ba0d1":{"path":"./analysis-batch50/L53.1/","sha":"bd2e723d0a47a3f85e8be05ff26923be3546edb530c667317261afcfe33b7c94","full":"bd2e723d0a47a3f85e8be05ff26923be3546edb530c667317261afcfe33b7c94","name":"الجاحظ","id":"openiti_8cb986f0101c24b8141ba0d1","source":"67561804a59cd493320324acdc3edd3261073ebcb7334a0012a271dc11c9650d","release":"L53.1","file":"audit50.html?work=31","series":true},"openiti_1143519bd116ddffe4ac0db1":{"path":"./analysis-batch50/L54.1/","sha":"0b4b2663f58d173f0e7891b404ee412b6bb1b413dccba786e204ad329b3125e1","full":"0b4b2663f58d173f0e7891b404ee412b6bb1b413dccba786e204ad329b3125e1","name":"الجاحظ","id":"openiti_1143519bd116ddffe4ac0db1","source":"42218e3d0be9e651686bde2c31e569bcf5e84c8264b138f7882077a0b249eb32","release":"L54.1","file":"audit50.html?work=32","series":true},"openiti_84735425f20cc62d49e70012":{"path":"./analysis-batch50/L55.1/","sha":"4330dfbd00b526c499358b83a702a1a4c8c216bf3b9135299da71674df7d53a0","full":"4330dfbd00b526c499358b83a702a1a4c8c216bf3b9135299da71674df7d53a0","name":"الجاحظ","id":"openiti_84735425f20cc62d49e70012","source":"7e76159d897f2625749a754cd7e86a369de95e460a9680a26d14349a26a25820","release":"L55.1","file":"audit50.html?work=33","series":true},"openiti_83128c430d0fb01c8287ef1a":{"path":"./analysis-batch50/L56.1/","sha":"2fa932a4441ad83b05793ab363f6fc8053382c109b7e17c69a0ebdc4bcae3124","full":"2fa932a4441ad83b05793ab363f6fc8053382c109b7e17c69a0ebdc4bcae3124","name":"الجاحظ","id":"openiti_83128c430d0fb01c8287ef1a","source":"faafb695fe18fd0564c4aa5ecb4463c73c41ddf2686fcaea2072bcb2b5ca0f59","release":"L56.1","file":"audit50.html?work=34","series":true},"openiti_0846c48e3a3d7710d88411e9":{"path":"./analysis-batch50/L57.1/","sha":"e63ac710f1eaf8967b00a41dadc5bef3ccd84c432a684012ca219945d419627f","full":"e63ac710f1eaf8967b00a41dadc5bef3ccd84c432a684012ca219945d419627f","name":"الجاحظ","id":"openiti_0846c48e3a3d7710d88411e9","source":"220fc3bb532eef44b35da112aea6e7e6fbc0e70ef1ad2b992005c010fbde0c2b","release":"L57.1","file":"audit50.html?work=35","series":true},"openiti_9eba0bd42bd55196f3093674":{"path":"./analysis-batch50/L58.1/","sha":"e09bdbef2371a152028667aaa554c1e46c55f08eae57e9e6066ba0e61bf061ed","full":"e09bdbef2371a152028667aaa554c1e46c55f08eae57e9e6066ba0e61bf061ed","name":"الجاحظ","id":"openiti_9eba0bd42bd55196f3093674","source":"5626e47a2b32ab4d1f4ed50617eb0711b7b7ceed893065e76c3642a24a9736d0","release":"L58.1","file":"audit50.html?work=36","series":true},"openiti_c948c2569a7ef04fcead1b69":{"path":"./analysis-batch50/L59.1/","sha":"4c4708889e5de8fe3e1947a54e78a9042267bc31e8c4897329e0b2a33bd8f5e2","full":"4c4708889e5de8fe3e1947a54e78a9042267bc31e8c4897329e0b2a33bd8f5e2","name":"البخاري","id":"openiti_c948c2569a7ef04fcead1b69","source":"dac4ffe4929728c263f96db8828d23ef0673e5fe82bdb941077a50b7cac16f2b","release":"L59.1","file":"audit50.html?work=37","series":true},"openiti_5f1863885efa9931cc4a2826":{"path":"./analysis-batch50/L60.1/","sha":"a71fc3b482835a1bee565029a52af92778c135f4aa98cd034acf5e19d00c64bb","full":"a71fc3b482835a1bee565029a52af92778c135f4aa98cd034acf5e19d00c64bb","name":"البخاري","id":"openiti_5f1863885efa9931cc4a2826","source":"3f7c9ebf153ffbaf1c19aa6237328062d1cced8952bd628d0ed653da8f8c5a73","release":"L60.1","file":"audit50.html?work=38","series":true},"openiti_94d6e6a31e10552bebee6b3b":{"path":"./analysis-batch50/L61.1/","sha":"1edc7dc9e5dcb1043161220e8aa21c17fc9b7912b30d779a79fd51388fd88daa","full":"1edc7dc9e5dcb1043161220e8aa21c17fc9b7912b30d779a79fd51388fd88daa","name":"البخاري","id":"openiti_94d6e6a31e10552bebee6b3b","source":"69e95684acfde24171d29dd7ba43ff2c8f9b54ade5e3ab0a73899c06671082b7","release":"L61.1","file":"audit50.html?work=39","series":true},"openiti_c0fdd7c4b90fda9fbd6d338f":{"path":"./analysis-batch50/L62.1/","sha":"a2abf226ddb00c12842e7147618cf0edd612389e8049872e75781599c3237c7e","full":"a2abf226ddb00c12842e7147618cf0edd612389e8049872e75781599c3237c7e","name":"البخاري","id":"openiti_c0fdd7c4b90fda9fbd6d338f","source":"95e8c28f19c3a0fcec11c6b003b03be557f9dc27e3f5bf0a4ed568fca6b782fa","release":"L62.1","file":"audit50.html?work=40","series":true},"openiti_ca52a3722c29631c4da8b73b":{"path":"./analysis-batch50/L63.1/","sha":"2a5ee497bfc0120181eefa0a49b14aa60ef27368e12aa7d49610d0a48807d1fa","full":"2a5ee497bfc0120181eefa0a49b14aa60ef27368e12aa7d49610d0a48807d1fa","name":"البخاري","id":"openiti_ca52a3722c29631c4da8b73b","source":"b2a255477e9d1b240aca4d04eb1fd64a0995a45b8645a550f1c452fe67c9928c","release":"L63.1","file":"audit50.html?work=41","series":true},"openiti_5557e348a1205a7962ec4163":{"path":"./analysis-batch50/L64.1/","sha":"142ac17b88678f66ef9906e165ea1ec5f93fb7bc0d06ac0daffd4f3bd7cef259","full":"142ac17b88678f66ef9906e165ea1ec5f93fb7bc0d06ac0daffd4f3bd7cef259","name":"الزبير بن بكّار","id":"openiti_5557e348a1205a7962ec4163","source":"e0f46f7f9e0f8880ca33870ed58b8875654bcae73baee8d2ac38794a85cbad58","release":"L64.1","file":"audit50.html?work=42","series":true},"openiti_a16bc6eaabf8738b2a0cc66d":{"path":"./analysis-batch50/L65.1/","sha":"90dd112c5ef65bc658e1a6dd699d0640853c072fb3db63beac729491ca599b80","full":"90dd112c5ef65bc658e1a6dd699d0640853c072fb3db63beac729491ca599b80","name":"الزبير بن بكّار","id":"openiti_a16bc6eaabf8738b2a0cc66d","source":"a5c9b2cc91f429fde57a9dc293957532aeb2d6407e3571cc5d38e17b1e2648fa","release":"L65.1","file":"audit50.html?work=43","series":true},"openiti_0c61379ee8af36abdc6011a4":{"path":"./analysis-batch50/L66.1/","sha":"f9c241049cad660ee63839928549c4ef1bd40310b6f139de87475bea013f79db","full":"f9c241049cad660ee63839928549c4ef1bd40310b6f139de87475bea013f79db","name":"الزبير بن بكّار","id":"openiti_0c61379ee8af36abdc6011a4","source":"b47f1d3d9fa5bc268b5d73384bae4e8696398fcfb06478688fc6ed520ac16c31","release":"L66.1","file":"audit50.html?work=44","series":true},"openiti_74f2aca44fe34de35317ae40":{"path":"./analysis-batch50/L67.1/","sha":"cf25d49c30cdf94e825377a029f072e514c0078a712074131e3990bb2c46890b","full":"cf25d49c30cdf94e825377a029f072e514c0078a712074131e3990bb2c46890b","name":"ابن عبد الحكم","id":"openiti_74f2aca44fe34de35317ae40","source":"dddd24486e40b85ff8d60e3c1ec23a65399e1578ab3aba386de7ffec24d3ee8b","release":"L67.1","file":"audit50.html?work=45","series":true},"openiti_09fddfd586805c79f86292f0":{"path":"./analysis-batch50/L68.1/","sha":"16e605d2fecef1742e423ebc0aa2f15799df00555c80c97744cef9e50fd31581","full":"16e605d2fecef1742e423ebc0aa2f15799df00555c80c97744cef9e50fd31581","name":"حنين بن إسحاق","id":"openiti_09fddfd586805c79f86292f0","source":"23ab8bc1aad005bb80cd080f88dc14bc4c5bc2db60520477b8bb310a3a1546dd","release":"L68.1","file":"audit50.html?work=46","series":true},"openiti_48a92dd34686202d4e21c31c":{"path":"./analysis-batch50/L69.1/","sha":"6b230bc102cf049c93b6cba877ad8270cfa9214045cdd7dabd16f4ecedbb1792","full":"6b230bc102cf049c93b6cba877ad8270cfa9214045cdd7dabd16f4ecedbb1792","name":"حنين بن إسحاق","id":"openiti_48a92dd34686202d4e21c31c","source":"10a6144766cd070d5e714a318d7c56d5b70a59a061a4ac63c42b318b0b4a43ea","release":"L69.1","file":"audit50.html?work=47","series":true},"openiti_16e224afdaed28ce4b92c162":{"path":"./analysis-batch50/L70.1/","sha":"1cd451db79417c7aecd38f04ac9ed1b9fdee4a13ff3a6958e3b66087abd35731","full":"1cd451db79417c7aecd38f04ac9ed1b9fdee4a13ff3a6958e3b66087abd35731","name":"الجوزجاني","id":"openiti_16e224afdaed28ce4b92c162","source":"308d2002e8cda3c838727506103b441b6666ff850c33e6231f506aca461bc415","release":"L70.1","file":"audit50.html?work=48","series":true},"openiti_fa042055f226f8f87a469382":{"path":"./analysis-batch50/L71.1/","sha":"432d81ffecc7f86940004a70da2a794333ca1b892c310a75f06b0fa433b42bbd","full":"432d81ffecc7f86940004a70da2a794333ca1b892c310a75f06b0fa433b42bbd","name":"العجلي","id":"openiti_fa042055f226f8f87a469382","source":"9cede8e8e5a52f237bdd3acb2090a9b0037d33ea4eb16270f07a97dc0f3cf59c","release":"L71.1","file":"audit50.html?work=49","series":true},"openiti_64b1a17ea8827ec317c7299d":{"path":"./analysis-batch50/L72.1/","sha":"e0fa3794d2b91138e69d0dbafe93b8c310d6e5719f3632f544c2d414ff12a41c","full":"e0fa3794d2b91138e69d0dbafe93b8c310d6e5719f3632f544c2d414ff12a41c","name":"مسلم","id":"openiti_64b1a17ea8827ec317c7299d","source":"22cc0f65d44b38e56a4d9b14f65ae1ff410f63f1789a8d0b2e90cf195bf8ae0f","release":"L72.1","file":"audit50.html?work=50","series":true},"openiti_435faa42056296770385064d":{"path":"./analysis-batch10/L73.1/","sha":"2cf39c3213579e425fafc2735c803cbf152de2246553be40b9e5243b3d06ee30","full":"2cf39c3213579e425fafc2735c803cbf152de2246553be40b9e5243b3d06ee30","name":"مسلم","id":"openiti_435faa42056296770385064d","source":"c8c4663317fd133b20301bc13ba84aecdee179861774273c5f2c46cd4dad950b","release":"L73.1","file":"audit10.html?work=1","series":true},"openiti_427fa04ee119827ddacb0935":{"path":"./analysis-batch10/L74.1/","sha":"09256e52ccf6e5188236cb78ed56c5b86ff2ef7100cf405784f8373de5589e78","full":"09256e52ccf6e5188236cb78ed56c5b86ff2ef7100cf405784f8373de5589e78","name":"مسلم","id":"openiti_427fa04ee119827ddacb0935","source":"8126f063f53504b68d6e9e133cec049c10acf498c501f5f4897013efc1e56d9e","release":"L74.1","file":"audit10.html?work=2","series":true},"openiti_d2d261c4542218c24b211630":{"path":"./analysis-batch10/L75.1/","sha":"0c1bda8fdae92b2f1162506acf03a04fe53c6f2ff7d041121c99a7458efc7f6d","full":"0c1bda8fdae92b2f1162506acf03a04fe53c6f2ff7d041121c99a7458efc7f6d","name":"عمر بن شبّة","id":"openiti_d2d261c4542218c24b211630","source":"5dd6837d45720c1ff7aba88aedd2c5aaa1b0ed81f01faa0ff91c9b9ce36c03f9","release":"L75.1","file":"audit10.html?work=3","series":true},"openiti_53ed9b9266b6c7e501df4bfc":{"path":"./analysis-batch10/L76.1/","sha":"ffebcf8be05d904ba0607070bda8657bf568e501ade160e343c6de477971c893","full":"ffebcf8be05d904ba0607070bda8657bf568e501ade160e343c6de477971c893","name":"المزني","id":"openiti_53ed9b9266b6c7e501df4bfc","source":"ac0da93a25e1e641c125a7320ee1c516a25cc7191cb358e40e7a99d6ea6d2443","release":"L76.1","file":"audit10.html?work=4","series":true},"openiti_42800f0ead7de73b3179db86":{"path":"./analysis-batch10/L77.1/","sha":"3d86fe6feed7902a08b91073ce7c486fba07ada2dbfa85bca942cf2ea1bcbb40","full":"3d86fe6feed7902a08b91073ce7c486fba07ada2dbfa85bca942cf2ea1bcbb40","name":"الفاكهي","id":"openiti_42800f0ead7de73b3179db86","source":"29caecd19775075a4bf37fec1bbdf9edbb94456d1da80bc6748af2eea64d1860","release":"L77.1","file":"audit10.html?work=5","series":true},"openiti_336ae33b518952b38a039948":{"path":"./analysis-batch10/L78.1/","sha":"804c6928c3ca5c0ae41a65b8fa0f8366cb84c430b9f4f94594128bc3f286a692","full":"804c6928c3ca5c0ae41a65b8fa0f8366cb84c430b9f4f94594128bc3f286a692","name":"أبو بكر المروذي","id":"openiti_336ae33b518952b38a039948","source":"178301d72668167d054688f102a4e873d5423251c9ec668e7e5a83488e788af7","release":"L78.1","file":"audit10.html?work=6","series":true},"openiti_29ef78efc3abe496edc36a54":{"path":"./analysis-batch10/L79.1/","sha":"7da9d043013577294bc8f2c0a87f55b101b377fdd6a0b39c7245de07629297ac","full":"7da9d043013577294bc8f2c0a87f55b101b377fdd6a0b39c7245de07629297ac","name":"ابن قتيبة","id":"openiti_29ef78efc3abe496edc36a54","source":"b068d59c6798c14cf54b5b81b78c0ad7eca8b0a8cd6a24229468714392187900","release":"L79.1","file":"audit10.html?work=7","series":true},"openiti_0c54918d0241a1ffce62a9bf":{"path":"./analysis-batch10/L80.1/","sha":"f636765af046ae6d9f3ca9235a02728a883deedfcba18fe200dd1a254ffc288f","full":"f636765af046ae6d9f3ca9235a02728a883deedfcba18fe200dd1a254ffc288f","name":"ابن قتيبة","id":"openiti_0c54918d0241a1ffce62a9bf","source":"2ea950440682fe8bdca3b6621e3a34a6a901afa969cceb571ca1cde9d91d465d","release":"L80.1","file":"audit10.html?work=8","series":true},"openiti_41676a2473de46fd764bf7e5":{"path":"./analysis-batch10/L81.1/","sha":"10f9f0a14550917ed25023aed5ad6320ec6726e5cfb887a19b66a68d7ce955ba","full":"10f9f0a14550917ed25023aed5ad6320ec6726e5cfb887a19b66a68d7ce955ba","name":"ابن قتيبة","id":"openiti_41676a2473de46fd764bf7e5","source":"4190cba676d311e58342f868e3ecac9c6d5341d015dcd5ba10bf7bf54f5b9f55","release":"L81.1","file":"audit10.html?work=9","series":true},"openiti_12a5c0beb93842e73637b901":{"path":"./analysis-batch10/L82.1/","sha":"2eaeffd3b23e2a7eafb1beb7d635aa542c629fb244a634ee228bc3fba82ba627","full":"2eaeffd3b23e2a7eafb1beb7d635aa542c629fb244a634ee228bc3fba82ba627","name":"ابن قتيبة","id":"openiti_12a5c0beb93842e73637b901","source":"63feaf90aae159bae10e1e371cb1233933f88525599b8fc5af5a11391738bee5","release":"L82.1","file":"audit10.html?work=10","series":true},"openiti_46e258eeba36460f63455f62":{"path":"./analysis-gharib/L83.1/","sha":"a8763aec2fd6f60431100f2446148a6dea389c53bf9f76f500f3f00a5523b281","full":"a8763aec2fd6f60431100f2446148a6dea389c53bf9f76f500f3f00a5523b281","name":"ابن قتيبة","id":"openiti_46e258eeba36460f63455f62","source":"0eb2ca2d633f67afc1a39681c3531c77565d3330536c9c5623a80d75da44ccc9","release":"L83.1","file":"gharib-hadith.html?view=register","series":true},"openiti_f0403718e53548d7a553d8e5":{"path":"./analysis-gharib-quran/L84.1/","sha":"ad0a9dda29ef6e153ca2baa59975a0cae109265f3b05e3d15bb11b604fad67e6","full":"ad0a9dda29ef6e153ca2baa59975a0cae109265f3b05e3d15bb11b604fad67e6","name":"ابن قتيبة","id":"openiti_f0403718e53548d7a553d8e5","source":"874b101e7aed664c56742c76aab7e4bb26cb35dd7f3e4a9503afcfde0cd363e5","release":"L84.1","file":"gharib-quran.html?view=register","series":true},"openiti_105f006cce9bd80f05bd5938":{"path":"./analysis-lafz/L85.1/","sha":"e259000550f184dd01e6f3cc2b8773ec278ee31ad7b24daf22dd435df157c543","full":"e259000550f184dd01e6f3cc2b8773ec278ee31ad7b24daf22dd435df157c543","name":"ابن قتيبة","id":"openiti_105f006cce9bd80f05bd5938","source":"6293354b075dce793164a4d00477bc6c4ccaaff3e1d6200fd80a9d95b5cc7d35","release":"L85.1","file":"ikhtilaf.html?view=register","series":true},"openiti_679b21e4d72428580ca52e3e":{"path":"./analysis-imama/L86.1/","sha":"ebfcabc639a22883ec95c7dc31aa3fe7f38499f7e80c4931d118f2bb737559ee","full":"ebfcabc639a22883ec95c7dc31aa3fe7f38499f7e80c4931d118f2bb737559ee","name":"منسوب إلى ابن قتيبة","id":"openiti_679b21e4d72428580ca52e3e","source":"c696b3f91e869a0ad68f6c0033bc5ee54bc1729cacabaa2fd397fe983c5df644","release":"L86.1","file":"imama.html?view=register","series":true},"openiti_5ff2cf1bbf8ed397f75261e8":{"path":"./analysis-jarathim/L87.1/","sha":"9c3555b5409cae2a8fe363eb0e6317ec9e94bf08d554b4734f2ba395356f2045","full":"9c3555b5409cae2a8fe363eb0e6317ec9e94bf08d554b4734f2ba395356f2045","name":"منسوب إلى ابن قتيبة","id":"openiti_5ff2cf1bbf8ed397f75261e8","source":"6183cb13839f39889566766dfad64a132591abfa00cb989375198800fadd6733","release":"L87.1","file":"jarathim.html?view=register","series":true},"openiti_19587eaac64312f192829b02":{"path":"./analysis-maani/L88.1/","sha":"2201e963dede7aa39b3cf1b3919d7771c5793f66b98c4ce3c1c8b89f072963e0","full":"2201e963dede7aa39b3cf1b3919d7771c5793f66b98c4ce3c1c8b89f072963e0","name":"ابن قتيبة","id":"openiti_19587eaac64312f192829b02","source":"36c62bdb31b33421cf4fc7ed5d564bc22ad4929c2eba55c77395021448487057","release":"L88.1","file":"maani.html?view=register","series":true},"openiti_0d6362216927d4892bcd719d":{"path":"./analysis-maarif/L89.1/","sha":"d845d307ac3cf49081d1183838192328cf677f34fd9b068f2c7b98c4ccb16805","full":"d845d307ac3cf49081d1183838192328cf677f34fd9b068f2c7b98c4ccb16805","name":"ابن قتيبة","id":"openiti_0d6362216927d4892bcd719d","source":"e1cba8b6b59ef6ced04f2e581b38e56b1066aaaa2e5cdfb2f36dd1097b7e3ae2","release":"L89.1","file":"maarif.html?view=register","series":true},"openiti_f30323814b4a4eb83ab2af9d":{"path":"./analysis-batch90/L90.1/","sha":"5ca4d694c222eeef674d08a082efc467c73026711c6218b14455c97adf2ed864","full":"5ca4d694c222eeef674d08a082efc467c73026711c6218b14455c97adf2ed864","name":"ابن قتيبة","id":"openiti_f30323814b4a4eb83ab2af9d","source":"0dfafddb6fe4732a849f2d4cb74613ce1df75f7bc7b27112293b976e0bdc6a77","release":"L90.1","file":"audit90.html?work=1","series":true},"openiti_0038c6afb338ed2e2c0de919":{"path":"./analysis-batch90/L91.1/","sha":"4773af836331a6f6732ed15cfb37be1caf4d8a06ed90b465d8be9db2054fa0a0","full":"4773af836331a6f6732ed15cfb37be1caf4d8a06ed90b465d8be9db2054fa0a0","name":"ابن قتيبة","id":"openiti_0038c6afb338ed2e2c0de919","source":"a4cbb2faa12ec1e871d67eb40fd38fdfeade1b08fb5cc6e0e0c10de1665b1854","release":"L91.1","file":"audit90.html?work=2","series":true},"openiti_d74a75464b30fa9bbc365c31":{"path":"./analysis-batch90/L92.1/","sha":"52dc8ec85cbe2825bf611354c020b871a843e369f6cb65578f226709af1b7f3e","full":"52dc8ec85cbe2825bf611354c020b871a843e369f6cb65578f226709af1b7f3e","name":"ابن قتيبة","id":"openiti_d74a75464b30fa9bbc365c31","source":"03a9496fd5cafe096ee77b2b22ced6144f7c68dac0d2efca78e3ea887e69f50b","release":"L92.1","file":"audit90.html?work=3","series":true},"openiti_051e04508c4a1c42e11df69a":{"path":"./analysis-batch90/L93.1/","sha":"166b569e60e63b01bfd2023276e2c4258c12e804823bf3f2f84c2c63a1959fdf","full":"166b569e60e63b01bfd2023276e2c4258c12e804823bf3f2f84c2c63a1959fdf","name":"ابن قتيبة","id":"openiti_051e04508c4a1c42e11df69a","source":"5bccd4ad03e7b3cc06c70aa1bd867ee40c2c7f589690b866d5c6e6309a012a86","release":"L93.1","file":"audit90.html?work=4","series":true},"openiti_ca15256eeda9811a7de03900":{"path":"./analysis-batch90/L94.1/","sha":"a78af63a2bd7f2c7fd3210899c63e880c9aed54102bd323ec0e3dab39d59b377","full":"a78af63a2bd7f2c7fd3210899c63e880c9aed54102bd323ec0e3dab39d59b377","name":"يعقوب بن سفيان الفسوي","id":"openiti_ca15256eeda9811a7de03900","source":"a9938f7eebfbd3efc16525f8c0aea77dff0a403ce38f72b0ead61f97904786a9","release":"L94.1","file":"audit90.html?work=5","series":true},"openiti_6b7389b5ef2e788d12b69cdc":{"path":"./analysis-batch90/L95.1/","sha":"6fb1432e4830c166b7892a14253d86e6d025a0a8bf3acd92e7b279bcbc9f1a45","full":"6fb1432e4830c166b7892a14253d86e6d025a0a8bf3acd92e7b279bcbc9f1a45","name":"يعقوب بن سفيان الفسوي","id":"openiti_6b7389b5ef2e788d12b69cdc","source":"50ef1d0772db3696a499b05b53e35c4d32023bad1a8cf9e59d5e929f25e3c3ff","release":"L95.1","file":"audit90.html?work=6","series":true},"openiti_1025712f724d39afbc48d736":{"path":"./analysis-batch90/L96.1/","sha":"6b5fed41aa4a9b35b38456089b80a9e13dc3c6ce1bb57c9bc4672af6073a17b5","full":"6b5fed41aa4a9b35b38456089b80a9e13dc3c6ce1bb57c9bc4672af6073a17b5","name":"البلاذري","id":"openiti_1025712f724d39afbc48d736","source":"26b9a9c225d2b611a4bee52c97c5c3e20af3fe2f81b0421a11402f8b54164aa6","release":"L96.1","file":"audit90.html?work=7","series":true},"openiti_469792a2acfe05fdaaeb8510":{"path":"./analysis-batch90/L97.1/","sha":"3a10c7ee3f58f7ba0685eea593357321a200d0bbb7bf4dfc80801dd5797ac97e","full":"3a10c7ee3f58f7ba0685eea593357321a200d0bbb7bf4dfc80801dd5797ac97e","name":"البلاذري","id":"openiti_469792a2acfe05fdaaeb8510","source":"14ffc19f9aad3b6d57846dd25a0941b9919ef26238ebb4b4d4e40032d02a0c10","release":"L97.1","file":"audit90.html?work=8","series":true},"openiti_62632ff67221321eaee9ddf3":{"path":"./analysis-batch90/L98.1/","sha":"407cdbb2a819fee91130eefc87e0ed5212f43e5ce7b4cdf0cb56d619663fc663","full":"407cdbb2a819fee91130eefc87e0ed5212f43e5ce7b4cdf0cb56d619663fc663","name":"ابن أبي خيثمة","id":"openiti_62632ff67221321eaee9ddf3","source":"7efc40b1ad7aad15fd7fabf59f2c754f65963a50a6965e363015905bf81665b9","release":"L98.1","file":"audit90.html?work=9","series":true},"openiti_99553afb5c3501ff13c4c983":{"path":"./analysis-batch90/L99.1/","sha":"6f6944583afb7cd945483d7027071f844fa59a72bf5651eaff86aaea516bff1d","full":"6f6944583afb7cd945483d7027071f844fa59a72bf5651eaff86aaea516bff1d","name":"الترمذي","id":"openiti_99553afb5c3501ff13c4c983","source":"6e7f82131fe6ea639803247259c813ab460734aff6c48f941c66bb1efe4aa892","release":"L99.1","file":"audit90.html?work=10","series":true},"openiti_bc68babec60988f4e0d73d98":{"path":"./analysis-tirmidhi/L100.1/","sha":"1ff2e7a8b4f48ab6313129e55808ca3f42397ada2e3a660760ca463e11f5fcc1","full":"1ff2e7a8b4f48ab6313129e55808ca3f42397ada2e3a660760ca463e11f5fcc1","name":"الترمذي","id":"openiti_bc68babec60988f4e0d73d98","source":"5bc99d3d942ceaa729a83c11389016d940ae11fb0b641a4e012c743f9e44b647","release":"L100.1","file":"tirmidhi.html?work=1","series":true},"openiti_bb9545450152875941ecd552":{"path":"./analysis-batch101/L101.1/","sha":"1c34b7195e6db1a057ab8b7ef4bbdcb9a47382a2364ac796aaab0429c045aeed","full":"1c34b7195e6db1a057ab8b7ef4bbdcb9a47382a2364ac796aaab0429c045aeed","name":"عثمان بن سعيد الدارمي","id":"openiti_bb9545450152875941ecd552","source":"2d81ed12645a2b6e3ee13241fa51848a80a2dd0f92aa65231fd1cbe8a01c6a09","release":"L101.1","file":"audit101.html?work=1","series":true},"openiti_d8ab905e4a0705b48fd85f77":{"path":"./analysis-batch101/L102.1/","sha":"227bd652c7522b619c2568361c7fd5db19e6facbcc7156fd0ffcbee4c4a2d3bd","full":"227bd652c7522b619c2568361c7fd5db19e6facbcc7156fd0ffcbee4c4a2d3bd","name":"يحيى بن معين · رواية عثمان الدارمي","id":"openiti_d8ab905e4a0705b48fd85f77","source":"c3c47451c296bfdabae48c82f724e4727a7a6e300d96c35453f96b0a42f414df","release":"L102.1","file":"audit101.html?work=2","series":true},"openiti_dbc4c02f449e538100c04c95":{"path":"./analysis-batch101/L103.1/","sha":"5582264170225ff19b783ec956c5f9c889f1e5b8d3c3ca9823cc69f70796aa18","full":"5582264170225ff19b783ec956c5f9c889f1e5b8d3c3ca9823cc69f70796aa18","name":"ابن طيفور","id":"openiti_dbc4c02f449e538100c04c95","source":"d676c4185231418251abcc8b2d0a1aa84b077fcd2d359a7169661f8de41dc9a0","release":"L103.1","file":"audit101.html?work=3","series":true},"openiti_899f7e9fd1721160d895dc9e":{"path":"./analysis-batch101/L104.1/","sha":"bfb8ebc6798e8f70020cd9235e5a572ce6c65caca7820f5f2aff70f24fe11818","full":"bfb8ebc6798e8f70020cd9235e5a572ce6c65caca7820f5f2aff70f24fe11818","name":"أبو زرعة الدمشقي","id":"openiti_899f7e9fd1721160d895dc9e","source":"7cd80153c0ac10783909c7e72fc4d11d938d72d5b6ebd545314d65df0f4e4054","release":"L104.1","file":"audit101.html?work=4","series":true},"openiti_ce403956348d581fdbd7c26b":{"path":"./analysis-batch101/L105.1/","sha":"45fe2e7da5388c815837cc53107f937064056ce5e159d439a83db5799f6a1f43","full":"45fe2e7da5388c815837cc53107f937064056ce5e159d439a83db5799f6a1f43","name":"ابن أبي الدنيا","id":"openiti_ce403956348d581fdbd7c26b","source":"b9573dd0ea31cd003dc73388402cddd8089188f9eb8f15729d3b7eb7941e8431","release":"L105.1","file":"audit101.html?work=5","series":true},"openiti_d080ed0e37b8d4e6fe2e4108":{"path":"./analysis-batch101/L106.1/","sha":"231f8056234c02099be1d922d7bed9250c73a0c1ceab8b4942451042b70532c7","full":"231f8056234c02099be1d922d7bed9250c73a0c1ceab8b4942451042b70532c7","name":"ابن أبي الدنيا","id":"openiti_d080ed0e37b8d4e6fe2e4108","source":"caf3c5d25e4f37d83c0d9e67ec7af96ec46736cc3f642c65ea18bcbf8d5bcaf4","release":"L106.1","file":"audit101.html?work=6","series":true},"openiti_54d8bad5ef5ce89ba6a6b2b1":{"path":"./analysis-batch101/L107.1/","sha":"22be39cf896c5cde421a8740fc82eee3225a2bbb096d83ad5f29bc0ff794565c","full":"22be39cf896c5cde421a8740fc82eee3225a2bbb096d83ad5f29bc0ff794565c","name":"ابن أبي الدنيا","id":"openiti_54d8bad5ef5ce89ba6a6b2b1","source":"bf1048ca3ada62b4866b9edbb571ee939a0a7e22e76f55277758a6c247c411fa","release":"L107.1","file":"audit101.html?work=7","series":true},"openiti_06bea53091194a8078a0e85d":{"path":"./analysis-batch101/L108.1/","sha":"616f9df83874399ae110d0dccafca031ec0a6ce8b8c920bfe569975ea790c29e","full":"616f9df83874399ae110d0dccafca031ec0a6ce8b8c920bfe569975ea790c29e","name":"ابن أبي الدنيا","id":"openiti_06bea53091194a8078a0e85d","source":"f0f64780a1fde251bf0f7bb267919740919295b4cd8002cc2b9527f424d97a25","release":"L108.1","file":"audit101.html?work=8","series":true},"openiti_d558f4a50a746e1f72efac62":{"path":"./analysis-batch101/L109.1/","sha":"9a25f7bd552f62350cd6f21a5c6a4b793489bad96eebb836552195dbca6daf44","full":"9a25f7bd552f62350cd6f21a5c6a4b793489bad96eebb836552195dbca6daf44","name":"ابن أبي الدنيا","id":"openiti_d558f4a50a746e1f72efac62","source":"57ea0de678db690e0380ac776089f5746a6622799984d9beb3335855f61ebe0f","release":"L109.1","file":"audit101.html?work=9","series":true},"openiti_220c238d4fba13b50404ee26":{"path":"./analysis-batch101/L110.1/","sha":"eee74c76736e46e36388e58230f17897c424130e0c84045f1017d36a5f81ee57","full":"eee74c76736e46e36388e58230f17897c424130e0c84045f1017d36a5f81ee57","name":"ابن أبي الدنيا","id":"openiti_220c238d4fba13b50404ee26","source":"dc3ec96f347b0b66530e28c6fcac832220e84131c5f22f42b1c7382c600e8727","release":"L110.1","file":"audit101.html?work=10","series":true},"openiti_0567aab4d332412c1aead659":{"path":"./analysis-batch101/L111.1/","sha":"535894d00a35546260a288c6c9a967d7c1f2484c6b8aa9160a78a669421675b0","full":"535894d00a35546260a288c6c9a967d7c1f2484c6b8aa9160a78a669421675b0","name":"ابن أبي الدنيا","id":"openiti_0567aab4d332412c1aead659","source":"c426983d7998b1607e98725f7c78368c02dd8fe77da6ca783c071bf719a356d0","release":"L111.1","file":"audit101.html?work=11","series":true},"openiti_395f6a5b44c9b4ef573ddf31":{"path":"./analysis-batch101/L112.1/","sha":"3f5de34df08dff32c5e8e934ec306d2239bd0c710f5210c4650026cb55466b2e","full":"3f5de34df08dff32c5e8e934ec306d2239bd0c710f5210c4650026cb55466b2e","name":"ابن أبي الدنيا","id":"openiti_395f6a5b44c9b4ef573ddf31","source":"472d862f627d2ee9dc4460f6938d1f2a1cfc357688a38cb90a67ba666a3dc046","release":"L112.1","file":"audit101.html?work=12","series":true},"openiti_54fa759d56898256b1fe2663":{"path":"./analysis-batch101/L113.1/","sha":"c6502ff68ee275a2dbe48705953f73ff743a612231154c0c74e22cf9d4f76c24","full":"c6502ff68ee275a2dbe48705953f73ff743a612231154c0c74e22cf9d4f76c24","name":"ابن أبي الدنيا","id":"openiti_54fa759d56898256b1fe2663","source":"fcb981d145d9b22b4f0c3b1e0b794eb9b7da1daa91bc2b71aa9740a0922c191c","release":"L113.1","file":"audit101.html?work=13","series":true},"openiti_9f87d2a74cbfa60fd52b4286":{"path":"./analysis-batch101/L114.1/","sha":"bcb3e24caf0988983fc3fb8ff35e59c06c813b2148e32a682735c6f020e7f69e","full":"bcb3e24caf0988983fc3fb8ff35e59c06c813b2148e32a682735c6f020e7f69e","name":"ابن أبي الدنيا","id":"openiti_9f87d2a74cbfa60fd52b4286","source":"e46d657e395b54006e803c6601de44c4e83628d3d5c349f28643d80ea131c85d","release":"L114.1","file":"audit101.html?work=14","series":true},"openiti_4146874a87ef2f86c3b28412":{"path":"./analysis-batch101/L115.1/","sha":"7e1678da09db2de7d9dd106e4b126c9baded7fd37976f144c7ad317e2636f6dd","full":"7e1678da09db2de7d9dd106e4b126c9baded7fd37976f144c7ad317e2636f6dd","name":"ابن أبي الدنيا","id":"openiti_4146874a87ef2f86c3b28412","source":"e16f8d6b0eeed7090259f0baa2447fed0903c9996eaf56360ddaca5450091995","release":"L115.1","file":"audit101.html?work=15","series":true},"openiti_91f32faf38cf78da49ab9a0d":{"path":"./analysis-batch101/L116.1/","sha":"d270383c0dd01cc08744a909a7f6f904ba0629ac27bdfa1569982f60ab073fe2","full":"d270383c0dd01cc08744a909a7f6f904ba0629ac27bdfa1569982f60ab073fe2","name":"ابن أبي الدنيا","id":"openiti_91f32faf38cf78da49ab9a0d","source":"6602eb052cd554103b19f076704630afbf43674b1bf074a102d7eb09ffd6fc2b","release":"L116.1","file":"audit101.html?work=16","series":true},"openiti_b7b28f011814a000d78b1e19":{"path":"./analysis-batch101/L117.1/","sha":"04b23a95dedaaf576b54d304219ea0648e879738a0c7fa8a0d1944f9d9abb819","full":"04b23a95dedaaf576b54d304219ea0648e879738a0c7fa8a0d1944f9d9abb819","name":"ابن أبي الدنيا","id":"openiti_b7b28f011814a000d78b1e19","source":"e0b61ab57ceaec5fa15b08e70aa671bc2367cc0b6340d595c248cb070b00d9b3","release":"L117.1","file":"audit101.html?work=17","series":true},"openiti_503582f93460fc0e0d7483d2":{"path":"./analysis-batch101/L118.1/","sha":"d75ad21c9c093ff9e78be993ffd10b03f524b4741cbebae151885bb52fbd9c37","full":"d75ad21c9c093ff9e78be993ffd10b03f524b4741cbebae151885bb52fbd9c37","name":"ابن أبي الدنيا","id":"openiti_503582f93460fc0e0d7483d2","source":"ef9199e27940d59abd5c664dd1eac079c5ea95a10d9ae23c69ff673d0da3e3ea","release":"L118.1","file":"audit101.html?work=18","series":true},"openiti_9bc255128927e95387c59120":{"path":"./analysis-batch101/L119.1/","sha":"b5de563ec9f0482bcb9d2107c70482f150fa6a83f75aa78bdcf7fe0d31b3afdb","full":"b5de563ec9f0482bcb9d2107c70482f150fa6a83f75aa78bdcf7fe0d31b3afdb","name":"ابن أبي الدنيا","id":"openiti_9bc255128927e95387c59120","source":"c8ff912420a54b9fe9b3bed7c2711ea3d410131f1974cdb52975ef86d2fb1599","release":"L119.1","file":"audit101.html?work=19","series":true},"openiti_67e5d122e638ae757ba99c30":{"path":"./analysis-batch101/L120.1/","sha":"4d333fa14cb0028611ec28f0bf180f8343e496a3d0de18edc62a347c351513b6","full":"4d333fa14cb0028611ec28f0bf180f8343e496a3d0de18edc62a347c351513b6","name":"ابن أبي الدنيا","id":"openiti_67e5d122e638ae757ba99c30","source":"50a723caf6e8fa79ac40ec962c826da39d30f4fd95acbc7bfb98cab0d38ecc4c","release":"L120.1","file":"audit101.html?work=20","series":true},"openiti_1cc4022df022682fe297f18f":{"path":"./analysis-batch121/L121.1/","sha":"42cb32d88fef8d8568523b737bbd01ef09f14d2ebe4b584a56d023e31945587b","full":"42cb32d88fef8d8568523b737bbd01ef09f14d2ebe4b584a56d023e31945587b","name":"ابن أبي الدنيا","id":"openiti_1cc4022df022682fe297f18f","source":"27395cbc1699eacbd5d46e77cdf4cbca5a4c486a9c69152db2ff2da73983eeb9","release":"L121.1","file":"audit121.html?work=1","series":true},"openiti_4ab49abcce551670919f718a":{"path":"./analysis-batch121/L122.1/","sha":"aec40bc37be87c83b9d8874b367fe5621107fad82c92a002deb0d0d19b85911f","full":"aec40bc37be87c83b9d8874b367fe5621107fad82c92a002deb0d0d19b85911f","name":"ابن أبي الدنيا","id":"openiti_4ab49abcce551670919f718a","source":"27dd28f7c34ddd1685247e8b7cd6fc206c19db0d5bdd0aa2e82e43be63dc46f9","release":"L122.1","file":"audit121.html?work=2","series":true},"openiti_63381200e60ad9e3e3717916":{"path":"./analysis-batch121/L123.1/","sha":"0936932f5165b163f654c43c49359d5dd1557e6084fac10a883e140cfebf601f","full":"0936932f5165b163f654c43c49359d5dd1557e6084fac10a883e140cfebf601f","name":"ابن أبي الدنيا","id":"openiti_63381200e60ad9e3e3717916","source":"bb3b92de5b2541ec8c043a84eff9e70646c4d922ebcc8d9dbdd2a9e946eb223f","release":"L123.1","file":"audit121.html?work=3","series":true},"openiti_95cac38d6d36693226d63076":{"path":"./analysis-batch121/L124.1/","sha":"86a91e42f68a6312d33c84ad3e11108c47700cd49d73486149246f7641c29dbd","full":"86a91e42f68a6312d33c84ad3e11108c47700cd49d73486149246f7641c29dbd","name":"ابن أبي الدنيا","id":"openiti_95cac38d6d36693226d63076","source":"67c9fcc260127543f3598af4502c47bdc0875388eb757482e358434018314baf","release":"L124.1","file":"audit121.html?work=4","series":true},"openiti_d87bd170ef57b8e4e3f50288":{"path":"./analysis-batch121/L125.1/","sha":"32a2031ab2a26a673a2e3140e3597c26ede9b025dd9320bb7cfacb6bf0f4d3ef","full":"32a2031ab2a26a673a2e3140e3597c26ede9b025dd9320bb7cfacb6bf0f4d3ef","name":"ابن أبي الدنيا","id":"openiti_d87bd170ef57b8e4e3f50288","source":"cfa52b9af8c5f124378da5371aa0a8bbe3c5bbc8e6529dfd2c0a569cda5d9d22","release":"L125.1","file":"audit121.html?work=5","series":true},"openiti_223e7454dae414e51e602151":{"path":"./analysis-batch121/L126.1/","sha":"610e5ee9f423d8f3eddbf7b3c08a693bf066064ee8a418f87b9c8e458f1294f9","full":"610e5ee9f423d8f3eddbf7b3c08a693bf066064ee8a418f87b9c8e458f1294f9","name":"ابن أبي الدنيا","id":"openiti_223e7454dae414e51e602151","source":"9d2b85d71ca8cba84321e4bf77d29679fc2b620bb0a585980467a6de295cae10","release":"L126.1","file":"audit121.html?work=6","series":true},"openiti_11c929532f5374b9ead32045":{"path":"./analysis-batch121/L127.1/","sha":"64cd3356e00c1a9eab3044f48b0d63c9ff9b84d58d43a03cb2ab78d6272eeace","full":"64cd3356e00c1a9eab3044f48b0d63c9ff9b84d58d43a03cb2ab78d6272eeace","name":"ابن أبي الدنيا","id":"openiti_11c929532f5374b9ead32045","source":"552b6a61db67d1d0bb7555b091d64e52b1526f1f05589991ce80925c639c8dcd","release":"L127.1","file":"audit121.html?work=7","series":true},"openiti_d8e02184ba1b555c1ea95ded":{"path":"./analysis-batch121/L128.1/","sha":"fa80cfa9b6d4c2bba1d95de5e3dacc57d22328ced193e84b4d52641166798385","full":"fa80cfa9b6d4c2bba1d95de5e3dacc57d22328ced193e84b4d52641166798385","name":"ابن أبي الدنيا","id":"openiti_d8e02184ba1b555c1ea95ded","source":"f9c6400acc92cf07a1bddb8aafea38ef4c803a5256473d19a16cf953b169bfed","release":"L128.1","file":"audit121.html?work=8","series":true},"openiti_62bb574226cd9aa678efa763":{"path":"./analysis-batch121/L129.1/","sha":"dc3e1b8c408c90ddd60ffe3b5376cc72f9f04ae5a07ac1debf2a4797f93efa53","full":"dc3e1b8c408c90ddd60ffe3b5376cc72f9f04ae5a07ac1debf2a4797f93efa53","name":"ابن أبي الدنيا","id":"openiti_62bb574226cd9aa678efa763","source":"cda0095e50bc097f3b94984a0f1b25bee21fbb4663f64947ea30e315050bb232","release":"L129.1","file":"audit121.html?work=9","series":true},"openiti_50b08a718aa766e07756deac":{"path":"./analysis-batch121/L130.1/","sha":"ea1b57392952f456d0d4a0a5b175b262a40d4de82d17257ad585100b3bfabb78","full":"ea1b57392952f456d0d4a0a5b175b262a40d4de82d17257ad585100b3bfabb78","name":"ابن أبي الدنيا","id":"openiti_50b08a718aa766e07756deac","source":"a2816f4aeacf8fc11ca5b7b78831f4d72e79a4c28bf82e69d3c4349e7c4d5265","release":"L130.1","file":"audit121.html?work=10","series":true},"openiti_fde22eafd99d18c4b1b3d9ec":{"path":"./analysis-batch121/L131.1/","sha":"73ffd46549d83c94ae5cd0589817eb2c9f1e866fac1b88f7b96de002ca882a9f","full":"73ffd46549d83c94ae5cd0589817eb2c9f1e866fac1b88f7b96de002ca882a9f","name":"ابن أبي الدنيا","id":"openiti_fde22eafd99d18c4b1b3d9ec","source":"b0ab2df7fd2da9f75c44da9bd3b5198ef34f449409e021995b526593cf6f8172","release":"L131.1","file":"audit121.html?work=11","series":true},"openiti_72b108ff4372dfefea0a2c8b":{"path":"./analysis-batch121/L132.1/","sha":"e9e56dfd0463f2d57c0ee059fbd82cacf5c2e06e0c8d65d4d4fb2bd91574114f","full":"e9e56dfd0463f2d57c0ee059fbd82cacf5c2e06e0c8d65d4d4fb2bd91574114f","name":"ابن أبي الدنيا","id":"openiti_72b108ff4372dfefea0a2c8b","source":"f213981ccc470d062d0f92d24d249f2102c8933d2d6a9f597d91cf4a6d1bce0a","release":"L132.1","file":"audit121.html?work=12","series":true},"openiti_efc25e7f1a88eba1aef96824":{"path":"./analysis-batch121/L133.1/","sha":"3fadeb61e09e9412e7e221b2413b1b09a0076f3764c08a1d0be7b71e7d8523de","full":"3fadeb61e09e9412e7e221b2413b1b09a0076f3764c08a1d0be7b71e7d8523de","name":"ابن أبي الدنيا","id":"openiti_efc25e7f1a88eba1aef96824","source":"e14b98214af514e32dcc91b3e430e1785468daf325a4f118330877434342396b","release":"L133.1","file":"audit121.html?work=13","series":true},"openiti_21f48dad8084d8ca5efb0ecf":{"path":"./analysis-batch121/L134.1/","sha":"36c72876ff65fd0e89f0fc6503d49e451e3419db4e6620e203c6933e4936e493","full":"36c72876ff65fd0e89f0fc6503d49e451e3419db4e6620e203c6933e4936e493","name":"ابن أبي الدنيا","id":"openiti_21f48dad8084d8ca5efb0ecf","source":"c36975e31efa35ac34af798d71dd0c8ae3ac2df86bb649f247339835f5180f1e","release":"L134.1","file":"audit121.html?work=14","series":true},"openiti_d652ff3428e144babbf8f7e4":{"path":"./analysis-batch121/L135.1/","sha":"ae814570fc210a8c9d31eba0c9e0a968205fe37420f629386c5abddb01e5857f","full":"ae814570fc210a8c9d31eba0c9e0a968205fe37420f629386c5abddb01e5857f","name":"ابن أبي الدنيا","id":"openiti_d652ff3428e144babbf8f7e4","source":"6530c008d1f083a0d540a657adf3dad753751466598967af6224e7ce548bb91b","release":"L135.1","file":"audit121.html?work=15","series":true},"openiti_cbb645dd8c3ff785a4a2e257":{"path":"./analysis-batch121/L136.1/","sha":"4bcb801a0f1af8a37c82a5070ba90805d545a14a494910aca52aea360b6ea8d9","full":"4bcb801a0f1af8a37c82a5070ba90805d545a14a494910aca52aea360b6ea8d9","name":"ابن أبي الدنيا","id":"openiti_cbb645dd8c3ff785a4a2e257","source":"215ca7d3c00ef35227465574717fc82fc955c4497d96e74b99f5d320723e56f5","release":"L136.1","file":"audit121.html?work=16","series":true},"openiti_162b5cb4a73662b9f1bf93c3":{"path":"./analysis-batch121/L137.1/","sha":"a381e7339b69da6d4c2d7f4cf81f3440d02e41c9abd03b61d462b8df68bc30e8","full":"a381e7339b69da6d4c2d7f4cf81f3440d02e41c9abd03b61d462b8df68bc30e8","name":"ابن أبي الدنيا","id":"openiti_162b5cb4a73662b9f1bf93c3","source":"a22c692cedae03befdf29578f476bd14d630a6d7987d7b524cae88812941a0bd","release":"L137.1","file":"audit121.html?work=17","series":true},"openiti_9b3d82a0d9240f07d8133d2c":{"path":"./analysis-batch121/L138.1/","sha":"5c8d2b5dd69070702855951e7f20bd0facdf913af0d2a41a4f5f90a2ad30a105","full":"5c8d2b5dd69070702855951e7f20bd0facdf913af0d2a41a4f5f90a2ad30a105","name":"ابن أبي الدنيا","id":"openiti_9b3d82a0d9240f07d8133d2c","source":"165fadd1392ce02471cc9352309acc4e874b54e49fe577a690eb471245f25856","release":"L138.1","file":"audit121.html?work=18","series":true},"openiti_11c4aec5c7a22f3da1306c7d":{"path":"./analysis-batch121/L139.1/","sha":"593476266fcc4eb8b7fd52eddf3931df43c25f61af0f8ec47c90ed1ddd558c34","full":"593476266fcc4eb8b7fd52eddf3931df43c25f61af0f8ec47c90ed1ddd558c34","name":"ابن أبي الدنيا","id":"openiti_11c4aec5c7a22f3da1306c7d","source":"1db01c95547d5fed87c65406178192e67389cdfcd85c6a82feb03fdc2a0842e8","release":"L139.1","file":"audit121.html?work=19","series":true},"openiti_3132f6e48b147e54216a4e32":{"path":"./analysis-batch121/L140.1/","sha":"1b401c1d00a18357eb76c3a12521fb63296f16834e037e88256ec94967808962","full":"1b401c1d00a18357eb76c3a12521fb63296f16834e037e88256ec94967808962","name":"ابن أبي الدنيا","id":"openiti_3132f6e48b147e54216a4e32","source":"435b6d1e8d34fc052ae03c997440e57431d84072c2890007862a0416fe191771","release":"L140.1","file":"audit121.html?work=20","series":true}};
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
            const box=section(c.name+" · "+c.release+" · "+titles[state]+(c.series?(line?" · IV, p. "+page+", l. "+line:""):" · p. "+page+(line?", l. "+line:"")),readings,"No new analysis assigned.");
            box.className=readings.length?"lisan-analysis":"lisan-review";
            const p=document.createElement("p"), link=document.createElement("a");
            p.lang="ar";p.dir="rtl";p.textContent=note;
            link.href="./"+c.file+(c.series?"&":"?")+"token="+ordinal;
            link.textContent="Review in context · "+surface;
            box.append(p,link);
            if(key && !c.series)box.append(document.createTextNode(" · For foreign names the root field is a lookup key."));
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
