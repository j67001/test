//https://github.com/LIUJEI/TB/blob/master/XB/金牌.js

import 'assets://js/lib/crypto-js.js';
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
const md5 = s => CryptoJS.MD5(s).toString();
const sha1 = s => CryptoJS.SHA1(s).toString();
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

  // --- 1. 左上角標：上映年月 (2026-02) ---
  // 假設 API 欄位名為 releaseDate 或 videoYear，若無則從 item 取
  const rawDate = item.vodPubdate || "";
  if (rawDate && rawDate.length >= 7) {
    // 提取前 7 碼，例如 "2026-02-22" -> "2026-02" -> "2602"
    //res['vod_year'] = rawDate.substring(2, 7).replace('-', '');
  }
  
// --- 開始處理副標題 (vod_remarks) ---
  // 假設 API 回傳的原始欄位中：
  // "remarks" 或 "vodRemarks" 通常代表更新狀態 (如：37全)
  // "score" 或 "vodScore" 代表評分 (如：5.5)
  
  // 相容多種狀態與評分欄位名稱，確保電視劇集數與評分不遺漏
  const status = String(item.vodRemarks || item.remarks || item.vodSerial || item.serial || item.msg || '').trim();
  const rawScore = item.vodDoubanScore ?? item.vodScore ?? item.score ?? '';
  const score = (rawScore !== '' && rawScore !== 0 && rawScore !== '0' && rawScore !== '0.0') ? String(rawScore).trim() : '';

  
  // 模擬 XBPQ 的 <div>&&</div>+✨+score\">&&</div> 效果
  if (status && score) {
    res['vod_remarks'] = `${status} ✨ ${score}`;
  } else if (score) {
    res['vod_remarks'] = `✨ ${score}`;
  } else {
    res['vod_remarks'] = status;
  }
  // --- 結束處理 ---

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
  const classes = (cRes.data || []).map(k => ({ type_name: k.typeName, type_id: k.typeId.toString() }));
  const filters = {};
  const baseSort = [{n: "最近更新", v: "1"},{n: "添加时间", v: "2"}, { n: "人气高低", v: "3" }, { n: "评分高低", v: "4" }];
  for (const [tid, d] of Object.entries(fRes.data || {})) {
    //const sortValues = tid === '0' ? baseSort.slice(1) : baseSort;
    //const sortValues = baseSort;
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
    filterStatus: "1",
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
