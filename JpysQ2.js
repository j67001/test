// 已移除 import 'assets://js/lib/crypto-js.js';

const { HOSTS, KEY, USER_AGENT } = {
  HOSTS: ["https://www.sizhengxt.com","https://www.hkybqufgh.com","https://www.jiabaide.cn","https://jxshdzs.com","https://2bwmv4.com","https://610pkea.com","https://www.hellosht52bwb.com"],
  KEY: "cb808529bae6b6be45ecfab29a4889bc",
  USER_AGENT: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.61 Safari/537.36"
};

let currentHost = '';

const guid = () => 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
  const r = Math.random() * 16 | 0;
  return (c === 'x' ? r : (r & 0x3 | 0x8)).toString(16);
});

// --- 內建純 JS 版 MD5 ---
function md5(str) {
  function utf8Encode(s) {
    return unescape(encodeURIComponent(s));
  }
  function add(x, y) {
    const lsw = (x & 0xffff) + (y & 0xffff);
    const msw = (x >> 16) + (y >> 16) + (lsw >> 16);
    return (msw << 16) | (lsw & 0xffff);
  }
  function rol(num, cnt) {
    return (num << cnt) | (num >>> (32 - cnt));
  }
  function cmn(q, a, b, x, s, t) {
    return add(rol(add(add(a, q), add(x, t)), s), b);
  }
  function ff(a, b, c, d, x, s, t) { return cmn((b & c) | (~b & d), a, b, x, s, t); }
  function gg(a, b, c, d, x, s, t) { return cmn((b & d) | (c & ~d), a, b, x, s, t); }
  function hh(a, b, c, d, x, s, t) { return cmn(b ^ c ^ d, a, b, x, s, t); }
  function ii(a, b, c, d, x, s, t) { return cmn(c ^ (b | ~d), a, b, x, s, t); }

  const s = utf8Encode(str);
  const n = s.length;
  const words = [];
  for (let i = 0; i < n; i++) {
    words[i >> 2] |= (s.charCodeAt(i) & 0xff) << ((i % 4) * 8);
  }
  words[n >> 2] |= 0x80 << ((n % 4) * 8);
  words[(((n + 8) >> 6) << 4) + 14] = n * 8;

  let a = 1732584193, b = -271733879, c = -1732584194, d = 271733878;
  for (let i = 0; i < words.length; i += 16) {
    const olda = a, oldb = b, oldc = c, oldd = d;
    a = ff(a, b, c, d, words[i + 0], 7, -680876936);
    d = ff(d, a, b, c, words[i + 1], 12, -389564586);
    c = ff(c, d, a, b, words[i + 2], 17, 606105819);
    b = ff(b, c, d, a, words[i + 3], 22, -1044525330);
    a = ff(a, b, c, d, words[i + 4], 7, -176418897);
    d = ff(d, a, b, c, words[i + 5], 12, 1200080426);
    c = ff(c, d, a, b, words[i + 6], 17, -1473231341);
    b = ff(b, c, d, a, words[i + 7], 22, -45705983);
    a = ff(a, b, c, d, words[i + 8], 7, 1770035416);
    d = ff(d, a, b, c, words[i + 9], 12, -1958414417);
    c = ff(c, d, a, b, words[i + 10], 17, -42063);
    b = ff(b, c, d, a, words[i + 11], 22, -1990404162);
    a = ff(a, b, c, d, words[i + 12], 7, 1804603682);
    d = ff(d, a, b, c, words[i + 13], 12, -40341101);
    c = ff(c, d, a, b, words[i + 14], 17, -1502002290);
    b = ff(b, c, d, a, words[i + 15], 22, 1236535329);

    a = gg(a, b, c, d, words[i + 1], 5, -165796510);
    d = gg(d, a, b, c, words[i + 6], 9, -1069501632);
    c = gg(c, d, a, b, words[i + 11], 14, 643717713);
    b = gg(b, c, d, a, words[i + 0], 20, -373897302);
    a = gg(a, b, c, d, words[i + 5], 5, -701558691);
    d = gg(d, a, b, c, words[i + 10], 9, 38016083);
    c = gg(c, d, a, b, words[i + 15], 14, -660478335);
    b = gg(b, c, d, a, words[i + 4], 20, -405537848);
    a = gg(a, b, c, d, words[i + 9], 5, 568446438);
    d = gg(d, a, b, c, words[i + 14], 9, -1019803690);
    c = gg(c, d, a, b, words[i + 3], 14, -187363961);
    b = gg(b, c, d, a, words[i + 8], 20, 1163531501);
    a = gg(a, b, c, d, words[i + 13], 5, -1444681467);
    d = gg(d, a, b, c, words[i + 2], 9, -51403784);
    c = gg(c, d, a, b, words[i + 7], 14, 1735328473);
    b = gg(b, c, d, a, words[i + 12], 20, -1926607734);

    a = hh(a, b, c, d, words[i + 5], 4, -378558);
    d = hh(d, a, b, c, words[i + 8], 11, -2022574463);
    c = hh(c, d, a, b, words[i + 11], 16, 1839030562);
    b = hh(b, c, d, a, words[i + 14], 23, -35309556);
    a = hh(a, b, c, d, words[i + 1], 4, -1530992060);
    d = hh(d, a, b, c, words[i + 4], 11, 1272893353);
    c = hh(c, d, a, b, words[i + 7], 16, -155497632);
    b = hh(b, c, d, a, words[i + 10], 23, -1094730640);
    a = hh(a, b, c, d, words[i + 13], 4, 681279174);
    d = hh(d, a, b, c, words[i + 0], 11, -358537222);
    c = hh(c, d, a, b, words[i + 3], 16, -722521979);
    b = hh(b, c, d, a, words[i + 6], 23, 76029189);
    a = hh(a, b, c, d, words[i + 9], 4, -640364487);
    d = hh(d, a, b, c, words[i + 12], 11, -421815835);
    c = hh(c, d, a, b, words[i + 15], 16, 530742520);
    b = hh(b, c, d, a, words[i + 2], 23, -995338651);

    a = ii(a, b, c, d, words[i + 0], 6, -198630844);
    d = ii(d, a, b, c, words[i + 7], 10, 1126891415);
    c = ii(c, d, a, b, words[i + 14], 15, -1416354905);
    b = ii(b, c, d, a, words[i + 5], 21, -57434055);
    a = ii(a, b, c, d, words[i + 12], 6, 1700485571);
    d = ii(d, a, b, c, words[i + 3], 10, -1894986606);
    c = ii(c, d, a, b, words[i + 10], 15, -1051523);
    b = ii(b, c, d, a, words[i + 1], 21, -2054922799);
    a = ii(a, b, c, d, words[i + 8], 6, 1873313359);
    d = ii(d, a, b, c, words[i + 15], 10, -30611744);
    c = ii(c, d, a, b, words[i + 6], 15, -1560198380);
    b = ii(b, c, d, a, words[i + 13], 21, 1309151649);
    a = ii(a, b, c, d, words[i + 4], 6, -145523070);
    d = ii(d, a, b, c, words[i + 11], 10, -1120210379);
    c = ii(c, d, a, b, words[i + 2], 15, 718787259);
    b = ii(b, c, d, a, words[i + 9], 21, -343485551);

    a = add(a, olda); b = add(b, oldb); c = add(c, oldc); d = add(d, oldd);
  }
  const hex = '0123456789abcdef';
  let out = '';
  for (const val of [a, b, c, d]) {
    for (let j = 0; j < 4; j++) {
      out += hex.charAt((val >> (j * 8 + 4)) & 0xf) + hex.charAt((val >> (j * 8)) & 0xf);
    }
  }
  return out;
}

// --- 內建純 JS 版 SHA1 ---
function sha1(str) {
  const s = unescape(encodeURIComponent(str));
  const n = s.length;
  const words = [];
  for (let i = 0; i < n; i++) {
    words[i >> 2] |= (s.charCodeAt(i) & 0xff) << (24 - (i % 4) * 8);
  }
  words[n >> 2] |= 0x80 << (24 - (n % 4) * 8);
  words[(((n + 8) >> 6) << 4) + 15] = n * 8;

  const rol = (num, cnt) => (num << cnt) | (num >>> (32 - cnt));
  let h0 = 0x67452301, h1 = 0xEFCDAB89, h2 = 0x98BADCFE, h3 = 0x10325476, h4 = 0xC3D2E1F0;
  const w = new Array(80);

  for (let i = 0; i < words.length; i += 16) {
    let a = h0, b = h1, c = h2, d = h3, e = h4;
    for (let t = 0; t < 80; t++) {
      w[t] = t < 16 ? (words[i + t] | 0) : rol(w[t - 3] ^ w[t - 8] ^ w[t - 14] ^ w[t - 16], 1);
      let f, k;
      if (t < 20) { f = (b & c) | (~b & d); k = 0x5A827999; }
      else if (t < 40) { f = b ^ c ^ d; k = 0x6ED9EBA1; }
      else if (t < 60) { f = (b & c) | (b & d) | (c & d); k = 0x8F1BBCDC; }
      else { f = b ^ c ^ d; k = 0xCA62C1D6; }
      const temp = (rol(a, 5) + f + e + k + w[t]) | 0;
      e = d; d = c; c = rol(b, 30); b = a; a = temp;
    }
    h0 = (h0 + a) | 0; h1 = (h1 + b) | 0; h2 = (h2 + c) | 0; h3 = (h3 + d) | 0; h4 = (h4 + e) | 0;
  }
  return [h0, h1, h2, h3, h4].map(v => (v >>> 0).toString(16).padStart(8, '0')).join('');
}

const toQueryString = obj => Object.keys(obj).filter(k => obj[k] != null && obj[k] !== '').map(k => `${k}=${obj[k]}`).join('&');
const getHeaders = (params = {}) => {
  const t = Date.now().toString();
  const sign = sha1(md5(toQueryString({ ...params, key: KEY, t })));
  return {
    'User-Agent': USER_AGENT,
    'Accept': 'application/json, text/plain, */*',
    'sign': sign,
    't': t,
    'deviceid': guid()
  };
};
const normalizeFieldName = k => {
  const l = k.toLowerCase();
  if (l.startsWith('vod') && l.length > 3) return 'vod_' + l.slice(3);
  if (l.startsWith('type') && l.length > 4) return 'type_' + l.slice(4);
  return l;
};
const normalizeVodList = list => (list || []).map(item => {
  const res = {};
  for (const [k, v] of Object.entries(item || {})) {
    if (v != null) res[normalizeFieldName(k)] = v;
  }

  const status = String(item.vodRemarks || item.remarks || item.vodSerial || item.serial || item.msg || '').trim();
  const rawScore = item.vodDoubanScore ?? item.vodScore ?? item.score ?? '';
  const score = (rawScore !== '' && rawScore !== 0 && rawScore !== '0' && rawScore !== '0.0') ? String(rawScore).trim() : '';

  if (status && score) {
    res['vod_remarks'] = `${status} ✨ ${score}`;
  } else if (score) {
    res['vod_remarks'] = `✨ ${score}`;
  } else {
    res['vod_remarks'] = status;
  }

  return res;
});

async function reqSafe(url, options = {}) {
  try {
    const res = await req(url, options);
    return JSON.parse(res.content);
  } catch {
    return {};
  }
}

async function init() {
  currentHost = HOSTS[Math.floor(Math.random() * HOSTS.length)];
  return true;
}

async function home() {
  const [cRes, fRes] = await Promise.all([
    reqSafe(`${currentHost}/api/mw-movie/anonymous/get/filer/type`, { headers: getHeaders() }),
    reqSafe(`${currentHost}/api/mw-movie/anonymous/v1/get/filer/list`, { headers: getHeaders() })
  ]);
const classes = (cRes.data || [])
  .filter(k => k.typeName !== '体育直播' && k.typeName !== '體育直播')
  .map(k => ({ type_name: k.typeName, type_id: k.typeId.toString() }));
  const filters = {};
  const baseSort = [{ n: "最近更新", v: "1" }, { n: "添加时间", v: "2" }, { n: "人气高低", v: "3" }, { n: "评分高低", v: "4" }];
  for (const [tid, d] of Object.entries(fRes.data || {})) {
    const sortValues = [...baseSort];
    const arr = [
      { key: "area", name: "地区", value: (d.districtList || []).map(i => ({ n: i.itemText.replace('中国', ''), v: i.itemText })) },
      { key: "year", name: "年份", value: (d.yearList || []).map(i => ({ n: i.itemText, v: i.itemText })) },
      { key: "sort", name: "排序", value: sortValues }
    ];
    if (d.plotList?.length) arr.splice(1, 0, { key: "v_class", name: "剧情", value: d.plotList.map(i => ({ n: i.itemText, v: i.itemText })) });
    if (tid == 88) { arr.shift(); }
    filters[tid] = arr;
  }
  return JSON.stringify({ class: classes, filters });
}

async function homeVod() {
  const [r1, r2] = await Promise.all([
    reqSafe(`${currentHost}/api/mw-movie/anonymous/v1/home/all/list`, { headers: getHeaders() }),
    reqSafe(`${currentHost}/api/mw-movie/anonymous/home/hotSearch`, { headers: getHeaders() })
    ]);
    let list = [];
    const data1 = r1.data || {};
    for (const k in data1) if (data1[k]?.list) list.push(...data1[k].list);
    if (Array.isArray(r2.data)) list.push(...r2.data);
    return JSON.stringify({ list: normalizeVodList(list) });
}

async function category(tid, pg, _, ext = {}) {
    const params = {
        area: ext.area || '',
        filterStatus: "",
        lang: ext.lang || '',
        pageNum: pg,
        pageSize: "30",
        sort: ext.sort || '1',
        sortBy: "1",
        type: ext.type || '',
        type1: tid,
        v_class: ext.v_class || '',
        year: ext.year || ''
    };
    const url = `${currentHost}/api/mw-movie/anonymous/video/list?${toQueryString(params)}`;
    const res = await reqSafe(url, { headers: getHeaders(params) });
    const vodList = normalizeVodList(res.data?.list || []);
    return JSON.stringify({
        list: vodList,
        page: +pg,
        pagecount: 9999,
        limit: 90,
        total: 999999
    });
}

async function detail(id) {
    const res = await reqSafe(`${currentHost}/api/mw-movie/anonymous/video/detail?id=${id}`, {
        headers: getHeaders({ id })
    });
    const vod = normalizeVodList([res.data])[0];
    if (!vod) return JSON.stringify({ list: [{ vod_id: id, vod_name: '加载失败', vod_play_url: '' }] });
    vod.vod_play_from = '金牌影院';
    const eps = vod.episodelist || [];
    if (eps.length === 0) {
        vod.vod_play_url = `${vod.vod_name}$${id}@@1`;
    } else if (eps.length === 1) {
        vod.vod_play_url = `${vod.vod_name}$${id}@@${eps[0].nid}`;
    } else {
        vod.vod_play_url = eps.map(ep => {
            const name = ep.name?.trim() || `第${ep.nid}集`;
            return `${name}$${id}@@${ep.nid}`;
        }).join('#');
    }
    delete vod.episodelist;
    return JSON.stringify({ list: [vod] });
}

async function play(_, id) {
    const [vid, nid] = id.split('@@');
    const url = `${currentHost}/api/mw-movie/anonymous/v2/video/episode/url?clientType=1&id=${vid}&nid=${nid}`;
    const res = await reqSafe(url, { headers: getHeaders({ clientType: '1', id: vid, nid }) });
    const urls = [];
    for (const item of res.data?.list || []) {
        urls.push(item.resolutionName, item.url);
    }
    return JSON.stringify({
        parse: 0,
        url: urls,
        header: {
            'User-Agent': USER_AGENT,
            'sec-ch-ua-platform': '"Windows"',
            'DNT': '1',
            'sec-ch-ua': '"Not/A)Brand";v="8", "Chromium";v="126", "Google Chrome";v="126"',
            'sec-ch-ua-mobile': '?0',
            'Origin': currentHost,
            'Referer': currentHost + '/'
        }
    });
}

async function search(wd, _, pg = "1") {
    const params = { keyword: wd, pageNum: pg, pageSize: "8", sourceCode: "1" };
    const url = `${currentHost}/api/mw-movie/anonymous/video/searchByWord?${toQueryString(params)}`;
    const res = await reqSafe(url, { headers: getHeaders(params) });
    const list = normalizeVodList(res.data?.result?.list || []);
    return JSON.stringify({ list, page: +pg });
}

export function __jsEvalReturn() {
    return { init, home, homeVod, category, detail, play, proxy: null, search };
}

