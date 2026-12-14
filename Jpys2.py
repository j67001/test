import hashlib
import json
import random
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import quote

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

try:
    from base.spider import Spider
except ImportError:
    class Spider:
        pass


class Spider(Spider):
    def getName(self):
        return "Aidianying_Fast"

    def init(self, extend=""):
        self.url_list = [
            "https://www.sizhengxt.com",
            "https://www.hkybqufgh.com",
            "https://www.jiabaide.cn",
            "https://jxshdzs.com",
            "https://2bwmv4.com",
            "https://610pkea.com",
            "https://www.hellosht52bwb.com",
        ]
        self.ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        self.error_url = "https://sf1-cdn-tos.huoshanstatic.com/obj/media-fe/xgplayer_doc_video/mp4/xgplayer-demo-720p.mp4"
        self.api_key = "cb808529bae6b6be45ecfab29a4889bc"

        self.session = requests.Session()
        adapter = HTTPAdapter(
            pool_connections=15,
            pool_maxsize=30,
            max_retries=Retry(total=1, backoff_factor=0.1, status_forcelist=[500, 502, 503, 504]),
        )
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        self.session.headers.update({"User-Agent": self.ua})

        self._home_cache = None
        self.home_url = self._race_and_preload()

    def _get_api_headers(self, sign_params="", referer=None):
        t = str(int(time.time() * 1000))
        raw = f"{sign_params}&key={self.api_key}&t={t}" if sign_params else f"key={self.api_key}&t={t}"
        md5_val = hashlib.md5(raw.encode("utf-8")).hexdigest()
        sign = hashlib.sha1(md5_val.encode("utf-8")).hexdigest()
        return {"Referer": referer or self.home_url, "t": t, "sign": sign}

    def _race_and_preload(self):
        def fetch(url):
            try:
                res = self.session.get(
                    f"{url}/api/mw-movie/anonymous/home/hotSearch",
                    headers=self._get_api_headers(referer=url),
                    timeout=3.0,  # 放寬超時，避免部分殼層網路延遲導致全滅
                )
                if res.status_code == 200:
                    data = res.json().get("data")
                    if data:
                        return url, data
            except Exception:
                pass
            return None

        executor = ThreadPoolExecutor(max_workers=len(self.url_list))
        futures = [executor.submit(fetch, u) for u in self.url_list]
        try:
            for f in as_completed(futures, timeout=3.5):
                res = f.result()
                if res:
                    self._home_cache = self._parse_vod_list(res[1])
                    return res[0]
        except Exception:
            pass
        finally:
            executor.shutdown(wait=False)

        return self.url_list[0]  # 預設回傳第一個主力網址，避免隨機抽到死鏈

    def _parse_vod_list(self, data_list):
        return [
            {
                "vod_id": str(i["vodId"]),  # 強制轉為字串，提高舊殼相容性
                "vod_name": str(i.get("vodName") or ""),
                "vod_pic": str(i.get("vodPic") or ""),
                "vod_remarks": self.format_remarks(i),
            }
            for i in data_list
            if i.get("vodId")
        ]


    def get_filters(self):
        def opts(pairs):
            return [{"n": "全部", "v": ""}] + [{"n": n, "v": v} for n, v in pairs]

        years = opts([(str(y), str(y)) for y in range(2026, 2009, -1)])
        sorts = [{"n": "最近更新", "v": "1"}, {"n": "上架時間", "v": "2"}, {"n": "人氣高低", "v": "3"}, {"n": "評分高低", "v": "4"}]
        m_sorts = [{"n": "上映時間", "v": "1"}] + sorts[1:]

        common_areas = [("大陸", "中国大陆"), ("香港", "中国香港"), ("台灣", "中国台湾"), ("日本", "日本"), ("韓國", "韩国"), ("美國", "美国"), ("泰國", "泰国"), ("其他", "其他")]
        movie_areas = common_areas[:3] + [("美國", "美国"), ("日本", "日本"), ("韓國", "韩国"), ("印度", "印度"), ("泰國", "泰国"), ("其他", "其他")]
        anime_areas = [("日本", "日本"), ("大陸", "中国大陆"), ("美國", "美国"), ("其他", "其他")]

        return {
            "1": [
                {"key": "area", "name": "地区", "value": opts(movie_areas)},
                {"key": "v_class", "name": "剧情", "value": opts([("動畫", "动画"), ("喜劇", "喜剧"), ("動作", "动作"), ("愛情", "爱情"), ("科幻", "科幻"), ("懸疑", "悬疑"), ("奇幻", "奇幻"), ("恐怖", "恐怖"), ("劇情", "剧情"), ("犯罪", "犯罪"), ("驚悚", "惊悚"), ("戰爭", "战争"), ("冒險", "冒险"), ("災難", "灾难"), ("倫理", "伦理"), ("其他", "其他")])},
                {"key": "year", "name": "年份", "value": years},
                {"key": "sort", "name": "排序", "value": m_sorts},
            ],
            "2": [
                {"key": "area", "name": "地区", "value": opts(common_areas)},
                {"key": "v_class", "name": "剧情", "value": opts([("古裝", "古装"), ("戰爭", "战争"), ("喜劇", "喜剧"), ("家庭", "家庭"), ("犯罪", "犯罪"), ("動作", "动作"), ("奇幻", "奇幻"), ("劇情", "剧情"), ("歷史", "历史"), ("短片", "短片"), ("其他", "其他")])},
                {"key": "year", "name": "年份", "value": years},
                {"key": "sort", "name": "排序", "value": sorts},
            ],
            "3": [
                {"key": "area", "name": "地区", "value": opts(common_areas)},
                {"key": "v_class", "name": "剧情", "value": opts([("真人秀", "真人秀"), ("音樂", "音乐"), ("脫口秀", "脱口秀")])},
                {"key": "year", "name": "年份", "value": years},
                {"key": "sort", "name": "排序", "value": sorts},
            ],
            "4": [
                {"key": "area", "name": "地区", "value": opts(anime_areas)},
                {"key": "v_class", "name": "剧情", "value": opts([("喜劇", "喜剧"), ("科幻", "科幻"), ("熱血", "热血"), ("冒險", "冒险"), ("動作", "动作"), ("運動", "运动"), ("戰爭", "战争"), ("兒童", "儿童")])},
                {"key": "year", "name": "年份", "value": years},
                {"key": "sort", "name": "排序", "value": sorts},
            ],
            "88": [
                {"key": "type", "name": "类型", "value": opts([("喜剧", "100"), ("古裝", "96"), ("劇情", "94"), ("奇幻", "99"), ("爱情", "95"), ("悬疑", "97"), ("惊悚", "98")])},
                {"key": "v_class", "name": "剧情", "value": opts([("逆襲", "逆袭"), ("甜寵", "甜宠"), ("虐戀", "虐恋"), ("穿越", "穿越"), ("重生", "重生"), ("劇情", "剧情"), ("科幻", "科幻"), ("武俠", "武侠"), ("愛情", "爱情"), ("動作", "动作"), ("戰爭", "战争"), ("冒險", "冒险"), ("其他", "其他")])},
                {"key": "year", "name": "年份", "value": years},
                {"key": "sort", "name": "排序", "value": sorts},
            ],
        }

    def format_remarks(self, item):
        if str(item.get("typeId1")) == "1":
            status = str(item.get("vodVersion") or "").strip()
        else:
            status = next((str(item.get(k)).strip() for k in ("vodRemarks", "remarks", "vodSerial", "serial", "msg") if item.get(k)), "")

        raw_score = str(item.get("vodDoubanScore") or item.get("vodScore") or item.get("score") or "").strip()
        score = raw_score if raw_score not in ("", "0", "0.0") else ""

        if status and score:
            return f"{status} ✨ {score}"
        return f"✨ {score}" if score else status

    def _parse_vod_list(self, data_list):
        return [
            {
                "vod_id": i["vodId"],
                "vod_name": i.get("vodName"),
                "vod_pic": i.get("vodPic"),
                "vod_remarks": self.format_remarks(i),
            }
            for i in data_list
            if i.get("vodId")
        ]

    def homeContent(self, filter):
        return {
            "class": [
                {"type_id": "1", "type_name": "电影"},
                {"type_id": "2", "type_name": "电视剧"},
                {"type_id": "3", "type_name": "综艺"},
                {"type_id": "4", "type_name": "动漫"},
                {"type_id": "88", "type_name": "短剧"},
            ],
            "filters": self.get_filters(),
        }

    def homeVideoContent(self):
        if self._home_cache:
            data, self._home_cache = self._home_cache, None
            return {"list": data}
        try:
            res = self.session.get(f"{self.home_url}/api/mw-movie/anonymous/home/hotSearch", headers=self._get_api_headers(), timeout=4)
            return {"list": self._parse_vod_list(res.json().get("data", []))}
        except Exception:
            return {"list": []}

    def categoryContent(self, cid, page, filter, ext):
        params = {"pageNum": str(page), "pageSize": "24", "type1": str(cid)}
        if isinstance(ext, str) and ext:
            try:
                ext = json.loads(ext)
            except Exception:
                ext = {}

        if isinstance(ext, dict):
            for k, v in ext.items():
                if v:
                    params[k] = str(v)
                    if k == "sort":
                        params["sortBy"] = "1"

        keys = sorted(params)
        headers = self._get_api_headers("&".join(f"{k}={params[k]}" for k in keys))
        query = "&".join(f"{k}={quote(params[k])}" for k in keys)

        try:
            res = self.session.get(f"{self.home_url}/api/mw-movie/anonymous/video/list?{query}", headers=headers, timeout=4).json()
            return {"list": self._parse_vod_list(res.get("data", {}).get("list", [])), "page": page}
        except Exception:
            return {"list": [], "page": page}

    def detailContent(self, did):
        ids = did[0]
        try:
            res = self.session.get(
                f"{self.home_url}/api/mw-movie/anonymous/video/detail?id={ids}",
                headers=self._get_api_headers(f"id={ids}"),
                timeout=6,
            )
            data = res.json().get("data", {})
            play_urls = [f"{i['name']}${ids}/{i['nid']}" for i in data.get("episodeList", [])]
            return {
                "list": [{
                    "type_name": data.get("typeName"),
                    "vod_id": ids,
                    "vod_name": data.get("vodName"),
                    "vod_remarks": self.format_remarks(data),
                    "vod_year": data.get("vodYear"),
                    "vod_area": data.get("vodArea"),
                    "vod_actor": data.get("vodActor"),
                    "vod_director": data.get("vodDirector"),
                    "vod_content": data.get("vodContent"),
                    "vod_play_from": "金牌",
                    "vod_play_url": "#".join(play_urls),
                }]
            }
        except Exception:
            return {"list": []}

    def searchContent(self, key, quick, page="1"):
        try:
            url = f"{self.home_url}/api/mw-movie/anonymous/video/searchByWord?keyword={quote(key)}&pageNum={page}&pageSize=12"
            headers = self._get_api_headers(f"keyword={key}&pageNum={page}&pageSize=12")
            res = self.session.get(url, headers=headers, timeout=6)
            return {"list": self._parse_vod_list(res.json().get("data", {}).get("result", {}).get("list", []))}
        except Exception:
            return {"list": []}

    def playerContent(self, flag, pid, vipFlags):
        _id, _nid = pid.split("/")
        try:
            url = f"{self.home_url}/api/mw-movie/anonymous/v2/video/episode/url?clientType=1&id={_id}&nid={_nid}"
            res = self.session.get(url, headers=self._get_api_headers(f"clientType=1&id={_id}&nid={_nid}"), timeout=6).json()
            urls = [val for item in res.get("data", {}).get("list", []) for val in (item["resolutionName"], item["url"])]
            return {"url": urls, "header": {"User-Agent": self.ua, "Referer": self.home_url}, "parse": 0}
        except Exception:
            return {"url": self.error_url, "parse": 0}

    def isVideoFormat(self, url):
        pass

    def manualVideoCheck(self):
        pass

    def localProxy(self, params):
        pass

    def destroy(self):
        if hasattr(self, "session"):
            self.session.close()
