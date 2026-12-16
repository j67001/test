import sys
import hashlib
import time
import requests
import re
import json
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from urllib.parse import quote

try:
    from base.spider import Spider
except ImportError:
    class Spider():
        def __init__(self): pass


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
            "https://www.hellosht52bwb.com"
        ]
        self.ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        self.error_url = "https://sf1-cdn-tos.huoshanstatic.com/obj/media-fe/xgplayer_doc_video/mp4/xgplayer-demo-720p.mp4"
        self.api_key = "cb808529bae6b6be45ecfab29a4889bc"

        self.session = requests.Session()
        # 優化 1：降低重試次數與退避時間，避免失效節點拖垮速度
        retry_strategy = Retry(total=1, backoff_factor=0.1, status_forcelist=[500, 502, 503, 504])
        adapter = HTTPAdapter(pool_connections=15, pool_maxsize=30, max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        self.session.headers.update({"User-Agent": self.ua})

        self._home_cache = None
        # 優化 2：賽馬模式，測速同時直接抓首頁資料
        self.home_url = self._race_and_preload()

    def _race_and_preload(self):
        t = str(int(time.time() * 1000))
        sign = self.get_sign(f'key={self.api_key}&t={t}')

        def fetch_home(url):
            try:
                headers = {'Referer': url, 't': t, 'sign': sign}
                res = self.session.get(
                    f'{url}/api/mw-movie/anonymous/home/hotSearch',
                    headers=headers,
                    timeout=1.8  # 縮短超時時間，只取反應極快的節點
                )
                if res.status_code == 200:
                    data = res.json().get('data', [])
                    if data:
                        return url, data
            except Exception:
                pass
            return None

        # 優化 3：不使用 with 語法，拿到第一個有效結果立刻 return，背景執行緒不阻塞主程式
        executor = ThreadPoolExecutor(max_workers=len(self.url_list))
        futures = [executor.submit(fetch_home, u) for u in self.url_list]
        try:
            for future in as_completed(futures, timeout=2.0):
                res = future.result()
                if res:
                    fastest_url, home_data = res
                    self._home_cache = self._parse_vod_list(home_data)
                    executor.shutdown(wait=False)
                    return fastest_url
        except Exception:
            pass

        executor.shutdown(wait=False)
        return random.choice(self.url_list)


    def _get_fastest_url(self):
        def check_url(url):
            try:
                res = self.session.head(url, timeout=2.5, allow_redirects=True)
                if res.status_code < 400:
                    return url
            except Exception:
                pass
            return None

        with ThreadPoolExecutor(max_workers=len(self.url_list)) as executor:
            futures = {executor.submit(check_url, u): u for u in self.url_list}
            for future in as_completed(futures):
                result = future.result()
                if result:
                    return result
        return random.choice(self.url_list)

    def get_sign(self, data_str):
        data_md5 = hashlib.md5(data_str.encode('utf-8')).hexdigest()
        return hashlib.sha1(data_md5.encode('utf-8')).hexdigest()

    def _get_api_headers(self, sign_params):
        t = str(int(time.time() * 1000))
        sign = self.get_sign(f'{sign_params}&key={self.api_key}&t={t}')
        return {
            'Referer': self.home_url,
            't': t,
            'sign': sign
        }

    def get_filters(self):
        years = [{'n': '全部', 'v': ''}] + [{'n': str(y), 'v': str(y)} for y in range(2026, 2009, -1)]
        sort_options = [
            {'n': '最近更新', 'v': '1'},
            {'n': '上架時間', 'v': '2'},
            {'n': '人氣高低', 'v': '3'},
            {'n': '評分高低', 'v': '4'}
        ]
        movie_sort = [{'n': '上映時間', 'v': '1'}] + sort_options[1:]

        return {
            '1': [
                {'key': 'area', 'name': '地区', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '大陸', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'},
                    {'n': '台灣', 'v': '中国台湾'}, {'n': '美國', 'v': '美国'}, {'n': '日本', 'v': '日本'},
                    {'n': '韓國', 'v': '韩国'}, {'n': '印度', 'v': '印度'}, {'n': '泰國', 'v': '泰国'},
                    {'n': '其他', 'v': '其他'}
                ]},
                {'key': 'v_class', 'name': '剧情', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '動畫', 'v': '动画'}, {'n': '喜劇', 'v': '喜剧'},
                    {'n': '動作', 'v': '动作'}, {'n': '愛情', 'v': '爱情'}, {'n': '科幻', 'v': '科幻'},
                    {'n': '懸疑', 'v': '悬疑'}, {'n': '奇幻', 'v': '奇幻'}, {'n': '恐怖', 'v': '恐怖'},
                    {'n': '劇情', 'v': '剧情'}, {'n': '犯罪', 'v': '犯罪'}, {'n': '驚悚', 'v': '惊悚'},
                    {'n': '戰爭', 'v': '战争'}, {'n': '冒險', 'v': '冒险'}, {'n': '災難', 'v': '灾难'},
                    {'n': '倫理', 'v': '伦理'}, {'n': '其他', 'v': '其他'}
                ]},
                {'key': 'year', 'name': '年份', 'value': years},
                {'key': 'sort', 'name': '排序', 'value': movie_sort}
            ],
            '2': [
                {'key': 'area', 'name': '地区', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '大陸', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'},
                    {'n': '台灣', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韓國', 'v': '韩国'},
                    {'n': '美國', 'v': '美国'}, {'n': '泰國', 'v': '泰国'}, {'n': '其他', 'v': '其他'}
                ]},
                {'key': 'v_class', 'name': '剧情', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '古裝', 'v': '古装'}, {'n': '戰爭', 'v': '战争'},
                    {'n': '喜劇', 'v': '喜剧'}, {'n': '家庭', 'v': '家庭'}, {'n': '犯罪', 'v': '犯罪'},
                    {'n': '動作', 'v': '动作'}, {'n': '奇幻', 'v': '奇幻'}, {'n': '劇情', 'v': '剧情'},
                    {'n': '歷史', 'v': '历史'}, {'n': '短片', 'v': '短片'}, {'n': '其他', 'v': '其他'}
                ]},
                {'key': 'year', 'name': '年份', 'value': years},
                {'key': 'sort', 'name': '排序', 'value': sort_options}
            ],
            '4': [
                {'key': 'area', 'name': '地区', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '日本', 'v': '日本'}, {'n': '大陸', 'v': '中国大陆'},
                    {'n': '美國', 'v': '美国'}, {'n': '其他', 'v': '其他'}
                ]},
                {'key': 'v_class', 'name': '剧情', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '喜劇', 'v': '喜剧'}, {'n': '科幻', 'v': '科幻'},
                    {'n': '熱血', 'v': '热血'}, {'n': '冒險', 'v': '冒险'}, {'n': '動作', 'v': '动作'},
                    {'n': '運動', 'v': '运动'}, {'n': '戰爭', 'v': '战争'}, {'n': '兒童', 'v': '儿童'}
                ]},
                {'key': 'year', 'name': '年份', 'value': years},
                {'key': 'sort', 'name': '排序', 'value': sort_options}
            ],
            '3': [
                {'key': 'area', 'name': '地区', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '大陸', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'},
                    {'n': '台灣', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韓國', 'v': '韩国'},
                    {'n': '美國', 'v': '美国'}, {'n': '其他', 'v': '其他'}
                ]},
                {'key': 'v_class', 'name': '剧情', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '真人秀', 'v': '真人秀'}, {'n': '音樂', 'v': '音乐'},
                    {'n': '脫口秀', 'v': '脱口秀'}
                ]},
                {'key': 'year', 'name': '年份', 'value': years},
                {'key': 'sort', 'name': '排序', 'value': sort_options}
            ],
            '88': [
                {'key': 'type', 'name': '类型', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '喜剧', 'v': '100'}, {'n': '古裝', 'v': '96'},
                    {'n': '劇情', 'v': '94'}, {'n': '奇幻', 'v': '99'}, {'n': '爱情', 'v': '95'},
                    {'n': '悬疑', 'v': '97'}, {'n': '惊悚', 'v': '98'}
                ]},
                {'key': 'v_class', 'name': '剧情', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '逆襲', 'v': '逆袭'}, {'n': '甜寵', 'v': '甜宠'},
                    {'n': '虐戀', 'v': '虐恋'}, {'n': '穿越', 'v': '穿越'}, {'n': '重生', 'v': '重生'},
                    {'n': '劇情', 'v': '剧情'}, {'n': '科幻', 'v': '科幻'}, {'n': '武俠', 'v': '武侠'},
                    {'n': '愛情', 'v': '爱情'}, {'n': '動作', 'v': '动作'}, {'n': '戰爭', 'v': '战争'},
                    {'n': '冒險', 'v': '冒险'}, {'n': '其他', 'v': '其他'}
                ]},
                {'key': 'year', 'name': '年份', 'value': years},
                {'key': 'sort', 'name': '排序', 'value': sort_options}
            ]
        }

    def format_remarks(self, item):
        if str(item.get('typeId1')) == '1':
            status = str(item.get('vodVersion') or '').strip()
        else:
            status = str(
                item.get('vodRemarks') or
                item.get('remarks') or
                item.get('vodSerial') or
                item.get('serial') or
                item.get('msg') or ''
            ).strip()

        raw_score = item.get('vodDoubanScore') or item.get('vodScore') or item.get('score') or ''
        score_str = str(raw_score).strip()
        score = score_str if score_str not in ('', '0', '0.0') else ''

        if status and score:
            return f"{status} ✨ {score}"
        elif score:
            return f"✨ {score}"
        return status

    def _parse_vod_list(self, data_list):
        return [
            {
                'vod_id': i.get('vodId'),
                'vod_name': i.get('vodName'),
                'vod_pic': i.get('vodPic'),
                # 'vod_year': str(i.get('vodPubdate') or '')[:4].translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')),
                # 'vod_year': str(i.get('vodPubdate') or '').strip().translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')),
                # 'vod_year': f"<small>{str(i.get('vodPubdate') or '').strip()}</small>",
                'vod_year': f"<span style='font-size: 50%;'>{str(i.get('vodPubdate') or '').strip()}</span>",
                'vod_remarks': self.format_remarks(i)
            }
            for i in data_list if i.get('vodId')
        ]

    def homeContent(self, filter):
        return {
            'class': [
                {'type_id': '1', 'type_name': '电影'},
                {'type_id': '2', 'type_name': '电视剧'},
                {'type_id': '3', 'type_name': '综艺'},
                {'type_id': '4', 'type_name': '动漫'},
                {'type_id': '88', 'type_name': '短剧'}
            ],
            'filters': self.get_filters()
        }

    def homeVideoContent(self):
        # 若初始化時已透過賽馬預載成功，直接秒開回傳
        if self._home_cache:
            data = self._home_cache
            self._home_cache = None  # 用完即清，確保下次手動重新整理時會抓最新資料
            return {'list': data}

        try:
            t = str(int(time.time() * 1000))
            h = {
                'Referer': self.home_url,
                't': t,
                'sign': self.get_sign(f'key={self.api_key}&t={t}')
            }
            res = self.session.get(f'{self.home_url}/api/mw-movie/anonymous/home/hotSearch', headers=h, timeout=4)
            data_list = res.json().get('data', [])
            return {'list': self._parse_vod_list(data_list)}
        except Exception:
            return {'list': []}

    def categoryContent(self, cid, page, filter, ext):
        params = {
            'pageNum': str(page),
            'pageSize': '24',
            'type1': str(cid)
        }

        # 相容 ext 為字串的情況
        if isinstance(ext, str) and ext:
            try:
                ext = json.loads(ext)
            except Exception:
                ext = {}

        if ext and isinstance(ext, dict):
            for k, v in ext.items():
                if v:
                    params[k] = str(v)
                    if k == 'sort':
                        params['sortBy'] = '1'

        # 1. 計算簽名用（必須使用原始未編碼字元，且按字母排序）
        sorted_keys = sorted(params.keys())
        sign_query = "&".join(f"{k}={params[k]}" for k in sorted_keys)
        h = self._get_api_headers(sign_query)

        # 2. 實際發送請求用（對參數值進行 URL 編碼，避免中文參數失效）
        req_query = "&".join(f"{k}={quote(params[k])}" for k in sorted_keys)

        try:
            url = f"{self.home_url}/api/mw-movie/anonymous/video/list?{req_query}"
            res = self.session.get(url, headers=h, timeout=4).json()
            data_list = res.get('data', {}).get('list', [])
            return {'list': self._parse_vod_list(data_list), 'page': page}
        except Exception:
            return {'list': [], 'page': page}

    def detailContent(self, did):
        ids = did[0]
        h = self._get_api_headers(f'id={ids}')
        try:
            res = self.session.get(f'{self.home_url}/api/mw-movie/anonymous/video/detail?id={ids}', headers=h, timeout=6)
            data = res.json().get('data', {})
            play_list = data.get('episodeList', [])
            vod_play_url = [f"{i['name']}${ids}/{i['nid']}" for i in play_list]
            video = {
                'type_name': data.get('typeName'),
                'vod_id': ids,
                'vod_name': data.get('vodName'),
                'vod_remarks': self.format_remarks(data),
                'vod_year': data.get('vodYear'),
                'vod_area': data.get('vodArea'),
                'vod_actor': data.get('vodActor'),
                'vod_director': data.get('vodDirector'),
                'vod_content': data.get('vodContent'),
                'vod_play_from': '金牌',
                'vod_play_url': '#'.join(vod_play_url)
            }
            return {"list": [video]}
        except Exception:
            return {'list': []}

    def searchContent(self, key, quick, page='1'):
        h = self._get_api_headers(f'keyword={key}&pageNum={page}&pageSize=12')
        try:
            url = f'{self.home_url}/api/mw-movie/anonymous/video/searchByWord?keyword={key}&pageNum={page}&pageSize=12'
            res = self.session.get(url, headers=h, timeout=6)
            data_list = res.json().get('data', {}).get('result', {}).get('list', [])
            return {'list': self._parse_vod_list(data_list)}
        except Exception:
            return {'list': []}

    def playerContent(self, flag, pid, vipFlags):
        data = pid.split('/')
        _id, _nid = data[0], data[1]
        h = self._get_api_headers(f'clientType=1&id={_id}&nid={_nid}')
        try:
            url = f'{self.home_url}/api/mw-movie/anonymous/v2/video/episode/url?clientType=1&id={_id}&nid={_nid}'
            res = self.session.get(url, headers=h, timeout=6).json()
            urls = []
            for item in res.get('data', {}).get('list', []):
                urls.append(item['resolutionName'])
                urls.append(item['url'])
            return {
                "url": urls,
                "header": {"User-Agent": self.ua, "Referer": self.home_url},
                "parse": 0
            }
        except Exception:
            return {"url": self.error_url, "parse": 0}

    def isVideoFormat(self, url): pass
    def manualVideoCheck(self): pass
    def localProxy(self, params): pass

    def destroy(self):
        if hasattr(self, 'session'):
            self.session.close()


if __name__ == '__main__':
    pass
