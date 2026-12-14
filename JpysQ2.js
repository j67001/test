// 適用於 TVBox / MarcoMovie (CatVodJS / QuickJS 環境)
const urlList = [
    "https://www.sizhengxt.com",
    "https://www.hkybqufgh.com",
    "https://www.jiabaide.cn",
    "https://jxshdzs.com",
    "https://2bwmv4.com",
    "https://610pkea.com",
    "https://www.hellosht52bwb.com"
];

const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36";
const ERROR_URL = "https://sf1-cdn-tos.huoshanstatic.com/obj/media-fe/xgplayer_doc_video/mp4/xgplayer-demo-720p.mp4";
const API_KEY = "cb808529bae6b6be45ecfab29a4889bc";

let homeUrl = urlList[Math.floor(Math.random() * urlList.length)];
let homeCache = null;

function getSign(dataStr) {
    const md5Str = CryptoJS.MD5(dataStr).toString();
    return CryptoJS.SHA1(md5Str).toString();
}

function getApiHeaders(signParams, targetUrl = homeUrl) {
    const t = String(Date.now());
    const rawStr = signParams ? `${signParams}&key=${API_KEY}&t=${t}` : `key=${API_KEY}&t=${t}`;
    const sign = getSign(rawStr);
    return {
        "User-Agent": UA,
        "Referer": targetUrl,
        "t": t,
        "sign": sign
    };
}

function formatRemarks(item) {
    let status = "";
    if (String(item.typeId1) === "1") {
        status = String(item.vodVersion || "").trim();
    } else {
        status = String(
            item.vodRemarks ||
            item.remarks ||
            item.vodSerial ||
            item.serial ||
            item.msg || ""
        ).trim();
    }

    const rawScore = item.vodDoubanScore || item.vodScore || item.score || "";
    const scoreStr = String(rawScore).trim();
    const score = (scoreStr && scoreStr !== "0" && scoreStr !== "0.0") ? scoreStr : "";

    if (status && score) {
        return `${status} ✨ ${score}`;
    } else if (score) {
        return `✨ ${score}`;
    }
    return status;
}

function parseVodList(dataList) {
    if (!Array.isArray(dataList)) return [];
    return dataList
        .filter(i => i && i.vodId)
        .map(i => ({
            vod_id: String(i.vodId),
            vod_name: i.vodName || "",
            vod_pic: i.vodPic || "",
            vod_remarks: formatRemarks(i)
        }));
}

function getFilters() {
    const years = [{ n: "全部", v: "" }];
    for (let y = 2026; y >= 2010; y--) {
        years.push({ n: String(y), v: String(y) });
    }

    const sortOptions = [
        { n: "最近更新", v: "1" },
        { n: "上架時間", v: "2" },
        { n: "人氣高低", v: "3" },
        { n: "評分高低", v: "4" }
    ];
    const movieSort = [{ n: "上映時間", v: "1" }, ...sortOptions.slice(1)];

    return {
        "1": [
            {
                key: "area", name: "地区", value: [
                    { n: "全部", v: "" }, { n: "大陸", v: "中国大陆" }, { n: "香港", v: "中国香港" },
                    { n: "台灣", v: "中国台湾" }, { n: "美國", v: "美国" }, { n: "日本", v: "日本" },
                    { n: "韓國", v: "韩国" }, { n: "印度", v: "印度" }, { n: "泰國", v: "泰国" },
                    { n: "其他", v: "其他" }
                ]
            },
            {
                key: "v_class", name: "剧情", value: [
                    { n: "全部", v: "" }, { n: "動畫", v: "动画" }, { n: "喜劇", v: "喜剧" },
                    { n: "動作", v: "动作" }, { n: "愛情", v: "爱情" }, { n: "科幻", v: "科幻" },
                    { n: "懸疑", v: "悬疑" }, { n: "奇幻", v: "奇幻" }, { n: "恐怖", v: "恐怖" },
                    { n: "劇情", v: "剧情" }, { n: "犯罪", v: "犯罪" }, { n: "驚悚", v: "惊悚" },
                    { n: "戰爭", v: "战争" }, { n: "冒險", v: "冒险" }, { n: "災難", v: "灾难" },
                    { n: "倫理", v: "伦理" }, { n: "其他", v: "其他" }
                ]
            },
            { key: "year", name: "年份", value: years },
            { key: "sort", name: "排序", value: movieSort }
        ],
        "2": [
            {
                key: "area", name: "地区", value: [
                    { n: "全部", v: "" }, { n: "大陸", v: "中国大陆" }, { n: "香港", v: "中国香港" },
                    { n: "台灣", v: "中国台湾" }, { n: "日本", v: "日本" }, { n: "韓國", v: "韩国" },
                    { n: "美國", v: "美国" }, { n: "泰國", v: "泰国" }, { n: "其他", v: "其他" }
                ]
            },
            {
                key: "v_class", name: "剧情", value: [
                    { n: "全部", v: "" }, { n: "古裝", v: "古装" }, { n: "戰爭", v: "战争" },
                    { n: "喜劇", v: "喜剧" }, { n: "家庭", v: "家庭" }, { n: "犯罪", v: "犯罪" },
                    { n: "動作", v: "动作" }, { n: "奇幻", v: "奇幻" }, { n: "劇情", v: "剧情" },
                    { n: "歷史", v: "历史" }, { n: "短片", v: "短片" }, { n: "其他", v: "其他" }
                ]
            },
            { key: "year", name: "年份", value: years },
            { key: "sort", name: "排序", value: sortOptions }
        ],
        "4": [
            {
                key: "area", name: "地区", value: [
                    { n: "全部", v: "" }, { n: "日本", v: "日本" }, { n: "大陸", v: "中国大陆" },
                    { n: "美國", v: "美国" }, { n: "其他", v: "其他" }
                ]
            },
            {
                key: "v_class", name: "剧情", value: [
                    { n: "全部", v: "" }, { n: "喜劇", v: "喜剧" }, { n: "科幻", v: "科幻" },
                    { n: "熱血", v: "热血" }, { n: "冒險", v: "冒险" }, { n: "動作", v: "动作" },
                    { n: "運動", v: "运动" }, { n: "戰爭", v: "战争" }, { n: "兒童", v: "儿童" }
                ]
            },
            { key: "year", name: "年份", value: years },
            { key: "sort", name: "排序", value: sortOptions }
        ],
        "3": [
            {
                key: "area", name: "地区", value: [
                    { n: "全部", v: "" }, { n: "大陸", v: "中国大陆" }, { n: "香港", v: "中国香港" },
                    { n: "台灣", v: "中国台湾" }, { n: "日本", v: "日本" }, { n: "韓國", v: "韩国" },
                    { n: "美國", v: "美国" }, { n: "其他", v: "其他" }
                ]
            },
            {
                key: "v_class", name: "剧情", value: [
                    { n: "全部", v: "" }, { n: "真人秀", v: "真人秀" }, { n: "音樂", v: "音乐" },
                    { n: "脫口秀", v: "脱口秀" }
                ]
            },
            { key: "year", name: "年份", value: years },
            { key: "sort", name: "排序", value: sortOptions }
        ],
        "88": [
            {
                key: "type", name: "类型", value: [
                    { n: "全部", v: "" }, { n: "喜剧", v: "100" }, { n: "古裝", v: "96" },
                    { n: "劇情", v: "94" }, { n: "奇幻", v: "99" }, { n: "爱情", v: "95" },
                    { n: "悬疑", v: "97" }, { n: "惊悚", v: "98" }
                ]
            },
            {
                key: "v_class", name: "剧情", value: [
                    { n: "全部", v: "" }, { n: "逆襲", v: "逆袭" }, { n: "甜寵", v: "甜宠" },
                    { n: "虐戀", v: "虐恋" }, { n: "穿越", v: "穿越" }, { n: "重生", v: "重生" },
                    { n: "劇情", v: "剧情" }, { n: "科幻", v: "科幻" }, { n: "武俠", v: "武侠" },
                    { n: "愛情", v: "爱情" }, { n: "動作", v: "动作" }, { n: "戰爭", v: "战争" },
                    { n: "冒險", v: "冒险" }, { n: "其他", v: "其他" }
                ]
            },
            { key: "year", name: "年份", value: years },
            { key: "sort", name: "排序", value: sortOptions }
        ]
    };
}

// 節點測速並預載首頁資料（支援同步或非同步 req 環境）
async function raceAndPreload() {
    const tasks = urlList.map(async (u) => {
        try {
            const headers = getApiHeaders("", u);
            const resp = await req(`${u}/api/mw-movie/anonymous/home/hotSearch`, {
                method: "get",
                headers: headers,
                timeout: 2000
            });
            const json = JSON.parse(resp.content);
            if (json && Array.isArray(json.data) && json.data.length > 0) {
                return { url: u, data: json.data };
            }
        } catch (e) {}
        throw new Error("Node failed");
    });

    try {
        const fastest = await Promise.any(tasks);
        homeUrl = fastest.url;
        homeCache = parseVodList(fastest.data);
    } catch (e) {
        // 若 Promise.any 皆失敗則維持預設隨機節點
    }
}

async function init(cfg) {
    await raceAndPreload();
}

async function home(filter) {
    return JSON.stringify({
        class: [
            { type_id: "1", type_name: "电影" },
            { type_id: "2", type_name: "电视剧" },
            { type_id: "3", type_name: "综艺" },
            { type_id: "4", type_name: "动漫" },
            { type_id: "88", type_name: "短剧" }
        ],
        filters: getFilters()
    });
}

async function homeVod() {
    if (homeCache) {
        const data = homeCache;
        homeCache = null;
        return JSON.stringify({ list: data });
    }

    try {
        const headers = getApiHeaders("");
        const resp = await req(`${homeUrl}/api/mw-movie/anonymous/home/hotSearch`, {
            method: "get",
            headers: headers,
            timeout: 4000
        });
        const json = JSON.parse(resp.content);
        const dataList = (json && json.data) ? json.data : [];
        return JSON.stringify({ list: parseVodList(dataList) });
    } catch (e) {
        return JSON.stringify({ list: [] });
    }
}

async function category(tid, pg, filter, extend) {
  // ... 前面組裝 reqQuery 與 headers 的邏輯
  try {
    const url = `${homeUrl}/api/mw-movie/anonymous/video/list?${reqQuery}`;
    const resp = await req(url, {
      method: "get",
      headers: headers,
      timeout: 4000
    });
    const json = JSON.parse(resp.content);
    const dataList = (json && json.data && json.data.list) ? json.data.list : [];
    return JSON.stringify({
      list: parseVodList(dataList),
      page: Number(pg)
    });
  } catch (e) {
    return JSON.stringify({ list: [], page: Number(pg) });
  }
}

async function detail(id) {
  const ids = Array.isArray(id) ? id[0] : String(id);
  const headers = getApiHeaders(`id=${ids}`);
  try {
    const url = `${homeUrl}/api/mw-movie/anonymous/video/detail?id=${ids}`;
    const resp = await req(url, {
      method: "get",
      headers: headers,
      timeout: 6000
    });
    const json = JSON.parse(resp.content);
    const data = (json && json.data) ? json.data : {};
    const playList = Array.isArray(data.episodeList) ? data.episodeList : [];
    const vodPlayUrl = playList.map(i => `${i.name}$${ids}/${i.nid}`);
    const video = {
      type_name: data.typeName || "",
      vod_id: ids,
      vod_name: data.vodName || "",
      vod_remarks: formatRemarks(data),
      vod_year: data.vodYear || "",
      vod_area: data.vodArea || "",
      vod_actor: data.vodActor || "",
      vod_director: data.vodDirector || "",
      vod_content: data.vodContent || "",
      vod_play_from: "金牌",
      vod_play_url: vodPlayUrl.join("#")
    };
    return JSON.stringify({ list: [video] });
  } catch (e) {
    return JSON.stringify({ list: [] });
  }
}

async function search(wd, quick, pg = "1") {
  const headers = getApiHeaders(`keyword=${wd}&pageNum=${pg}&pageSize=12`);
  try {
    const url = `${homeUrl}/api/mw-movie/anonymous/video/searchByWord?keyword=${encodeURIComponent(wd)}&pageNum=${pg}&pageSize=12`;
    const resp = await req(url, {
      method: "get",
      headers: headers,
      timeout: 6000
    });
    const json = JSON.parse(resp.content);
    const dataList = (json && json.data && json.data.result && json.data.result.list)
      ? json.data.result.list
      : [];
    return JSON.stringify({ list: parseVodList(dataList) });
  } catch (e) {
    return JSON.stringify({ list: [] });
  }
}

async function play(flag, id, flags) {
  const parts = String(id).split("/");
  const _id = parts[0];
  const _nid = parts[1];
  const headers = getApiHeaders(`clientType=1&id=${_id}&nid=${_nid}`);
  try {
    const url = `${homeUrl}/api/mw-movie/anonymous/v2/video/episode/url?clientType=1&id=${_id}&nid=${_nid}`;
    const resp = await req(url, {
      method: "get",
      headers: headers,
      timeout: 6000
    });
    const json = JSON.parse(resp.content);
    const list = (json && json.data && Array.isArray(json.data.list)) ? json.data.list : [];
    const urls = [];
    for (const item of list) {
      if (item.resolutionName && item.url) {
        urls.push(item.resolutionName);
        urls.push(item.url);
      }
    }
    return JSON.stringify({
      url: urls.length > 0 ? urls : ERROR_URL,
      header: {
        "User-Agent": UA,
        "Referer": homeUrl
      },
      parse: 0
    });
  } catch (e) {
    return JSON.stringify({ url: ERROR_URL, parse: 0 });
  }
}

export function __jsEvalReturn() {
  return {
    init: init,
    home: home,
    homeVod: homeVod,
    category: category,
    detail: detail,
    search: search,
    play: play
  };
}
