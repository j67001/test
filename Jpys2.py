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

        # 核心加速點 1：建立全局 Session 並配置連線池與自動重試
        self.session = requests.Session()
        retry_strategy = Retry(
            total=2,
            backoff_factor=0.3,
            status_forcelist=[429, 500, 502, 503, 504]
        )
        adapter = HTTPAdapter(pool_connections=10, pool_maxsize=20, max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        self.session.headers.update({"User-Agent": self.ua})

        # 核心加速點 2：併發測速，自動選定最快的可用域名
        self.home_url = self._get_fastest_url()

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

    def homeContent(self, filter):
        classes = [
            {'type_id': '1', 'type_name': '電影'},
            {'type_id': '2', 'type_name': '電視劇'},
            {'type_id': '4', 'type_name': '動漫'},
            {'type_id': '3', 'type_name': '綜藝'},
            {'type_id': '88', 'type_name': '短劇'}
        ]
        return {
            'class': classes,
            'filters': self.get_filters()
        }

    def get_filters(self):
        years = [{'n': '全部', 'v': ''}] + [{'n': str(y), 'v': f'/year/{y}'} for y in range(2026, 2009, -1)]
        sort_options = [
            {'n': '最近更新', 'v': '/sort/1/sortBy/1'},
            {'n': '上架時間', 'v': '/sort/2/sortBy/1'},
            {'n': '人氣高低', 'v': '/sort/3/sortBy/1'},
            {'n': '評分高低', 'v': '/sort/4/sortBy/1'}
        ]
        movie_sort = [{'n': '上映時間', 'v': '/sort/1/sortBy/1'}] + sort_options[1:]

        return {
            '1': [
                {'key': 'area', 'name': '地区', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '大陸', 'v': '/area/中国大陆'}, {'n': '香港', 'v': '/area/中国香港'},
                    {'n': '台灣', 'v': '/area/中国台湾'}, {'n': '美國', 'v': '/area/美国'}, {'n': '日本', 'v': '/area/日本'},
                    {'n': '韓國', 'v': '/area/韩国'}, {'n': '印度', 'v': '/area/印度'}, {'n': '泰國', 'v': '/area/泰国'},
                    {'n': '其他', 'v': '/area/其他'}
                ]},
                {'key': 'type', 'name': '类型', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '動畫', 'v': '/type/33'}, {'n': '喜劇', 'v': '/type/22'},
                    {'n': '動作', 'v': '/type/23'}, {'n': '科幻', 'v': '/type/30'}, {'n': '愛情', 'v': '/type/26'},
                    {'n': '懸疑', 'v': '/type/27'}, {'n': '奇幻', 'v': '/type/87'}, {'n': '劇情', 'v': '/type/37'},
                    {'n': '恐怖', 'v': '/type/36'}, {'n': '犯罪', 'v': '/type/35'}, {'n': '驚悚', 'v': '/type/34'},
                    {'n': '戰爭', 'v': '/type/25'}, {'n': '冒險', 'v': '/type/31'}, {'n': '災難', 'v': '/type/81'},
                    {'n': '倫理', 'v': '/type/83'}, {'n': '其他', 'v': '/type/43'}
                ]},
                {'key': 'year', 'name': '年份', 'value': years},
                {'key': 'by', 'name': '排序', 'value': movie_sort}
            ],
            '2': [
                {'key': 'area', 'name': '地区', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '大陸', 'v': '/area/中国大陆'}, {'n': '香港', 'v': '/area/中国香港'},
                    {'n': '台灣', 'v': '/area/中国台湾'}, {'n': '日本', 'v': '/area/日本'}, {'n': '韓國', 'v': '/area/韩国'},
                    {'n': '美國', 'v': '/area/美国'}, {'n': '泰國', 'v': '/area/泰国'}, {'n': '其他', 'v': '/area/其他'}
                ]},
                {'key': 'class', 'name': '剧情', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '古裝', 'v': '/class/古装'}, {'n': '戰爭', 'v': '/class/战争'},
                    {'n': '喜劇', 'v': '/class/喜剧'}, {'n': '家庭', 'v': '/class/家庭'}, {'n': '犯罪', 'v': '/class/犯罪'},
                    {'n': '動作', 'v': '/class/动作'}, {'n': '奇幻', 'v': '/class/奇幻'}, {'n': '劇情', 'v': '/class/剧情'},
                    {'n': '歷史', 'v': '/class/历史'}, {'n': '短片', 'v': '/class/短片'}, {'n': '其他', 'v': '/class/其他'}
                ]},
                {'key': 'year', 'name': '年份', 'value': years},
                {'key': 'by', 'name': '排序', 'value': sort_options}
            ],
            '4': [
                {'key': 'area', 'name': '地区', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '日本', 'v': '/area/日本'}, {'n': '大陸', 'v': '/area/中国大陆'},
                    {'n': '美國', 'v': '/area/美国'}, {'n': '其他', 'v': '/area/其他'}
                ]},
                {'key': 'class', 'name': '剧情', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '喜劇', 'v': '/class/喜剧'}, {'n': '科幻', 'v': '/class/科幻'},
                    {'n': '熱血', 'v': '/class/热血'}, {'n': '冒險', 'v': '/class/冒险'}, {'n': '動作', 'v': '/class/动作'},
                    {'n': '運動', 'v': '/class/运动'}, {'n': '戰爭', 'v': '/class/战争'}, {'n': '兒童', 'v': '/class/儿童'}
                ]},
                {'key': 'year', 'name': '年份', 'value': years},
                {'key': 'by', 'name': '排序', 'value': sort_options}
            ],
            '3': [
                {'key': 'area', 'name': '地区', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '大陸', 'v': '/area/中国大陆'}, {'n': '香港', 'v': '/area/中国香港'},
                    {'n': '台灣', 'v': '/area/中国台湾'}, {'n': '日本', 'v': '/area/日本'}, {'n': '韓國', 'v': '/area/韩国'},
                    {'n': '美國', 'v': '/area/美国'}, {'n': '其他', 'v': '/area/其他'}
                ]},
                {'key': 'class', 'name': '剧情', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '真人秀', 'v': '/class/真人秀'}, {'n': '音樂', 'v': '/class/音乐'},
                    {'n': '脫口秀', 'v': '/class/脱口秀'}
                ]},
                {'key': 'year', 'name': '年份', 'value': years},
                {'key': 'by', 'name': '排序', 'value': sort_options}
            ],
            '88': [
                {'key': 'type', 'name': '类型', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '喜剧', 'v': '/type/100'}, {'n': '古裝', 'v': '/type/96'},
                    {'n': '劇情', 'v': '/type/94'}, {'n': '奇幻', 'v': '/type/99'}, {'n': '爱情', 'v': '/type/95'},
                    {'n': '悬疑', 'v': '/type/97'}, {'n': '惊悚', 'v': '/type/98'}
                ]},
                {'key': 'class', 'name': '剧情', 'value': [
                    {'n': '全部', 'v': ''}, {'n': '逆襲', 'v': '/class/逆袭'}, {'n': '甜寵', 'v': '/class/甜宠'},
                    {'n': '虐戀', 'v': '/class/虐恋'}, {'n': '穿越', 'v': '/class/穿越'}, {'n': '重生', 'v': '/class/重生'},
                    {'n': '劇情', 'v': '/class/剧情'}, {'n': '科幻', 'v': '/class/科幻'}, {'n': '武俠', 'v': '/class/武侠'},
                    {'n': '愛情', 'v': '/class/爱情'}, {'n': '動作', 'v': '/class/动作'}, {'n': '戰爭', 'v': '/class/战争'},
                    {'n': '冒險', 'v': '/class/冒险'}, {'n': '其他', 'v': '/class/其他'}
                ]},
                {'key': 'year', 'name': '年份', 'value': years},
                {'key': 'by', 'name': '排序', 'value': sort_options}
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
                'vod_remarks': self.format_remarks(i)
            }
            for i in data_list if i.get('vodId')
        ]

    def homeVideoContent(self):
        try:
            h = self._get_api_headers('')
            # 修正空參數簽名格式 (接續上一段的 try 區塊)
            t = h['t']
            h['sign'] = self.get_sign(f'key={self.api_key}&t={t}')
            res = self.session.get(f'{self.home_url}/api/mw-movie/anonymous/home/hotSearch', headers=h, timeout=5)
            data_list = res.json().get('data', [])
            return {'list': self._parse_vod_list(data_list)}
        except Exception:
            return {'list': []}

    def categoryContent(self, cid, page, filter, ext):
        video_list = []
        params = "".join(ext.get(key, "") for key in ['type', 'class', 'area', 'year', 'lang', 'by'])
        url = f"{self.home_url}/vod/show/id/{cid}{params}/page/{page}"
        try:
            # 核心加速點 3 & 4：使用 Session 連線池與快速 JSON 解碼取代逐字元迴圈
            res = self.session.get(url, headers={"Referer": self.home_url}, timeout=6)
            res.encoding = 'utf-8'
            text = res.text
            match = re.search(r'(?:\\?"list\\?")\s*:\s*(\[\{.*?\}\])', text)
            if match:
                raw_json = match.group(1)
                if '\\"' in raw_json:
                    raw_json = raw_json.replace('\\\\', '\\').replace('\\"', '"')
                data_list = json.loads(raw_json)
                video_list = self._parse_vod_list(data_list)
        except Exception as e:
            print(f"Category Error: {e}")
        return {'list': video_list, 'page': page}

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
