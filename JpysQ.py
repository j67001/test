# -*- coding: utf-8 -*-
import sys
import hashlib
import time
import random
import uuid
import requests

try:
    from base.spider import Spider
except ImportError:
    class Spider():
        def __init__(self): pass

class Spider(Spider):
    def getName(self):
        return "金牌影院"

    def init(self, extend):
        self.hosts = [
            "https://www.sizhengxt.com",
            "https://www.hkybqufgh.com",
            "https://www.jiabaide.cn",
            "https://jxshdzs.com",
            "https://2bwmv4.com",
            "https://610pkea.com",
            "https://www.hellosht52bwb.com"
        ]
        self.home_url = random.choice(self.hosts)
        self.ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.61 Safari/537.36"
        self.api_key = "cb808529bae6b6be45ecfab29a4889bc"
        self.error_url = "https://huoshanstatic.com"

    def get_headers(self, params=None):
        if params is None:
            params = {}
        t = str(int(time.time() * 1000))
        # 過濾空值並依照 JS 邏輯拼接參數，最後加上 key 與 t
        sign_dict = {k: v for k, v in params.items() if v is not None and v != ''}
        sign_dict['key'] = self.api_key
        sign_dict['t'] = t
        query_str = '&'.join([f"{k}={v}" for k, v in sign_dict.items()])
        
        data_md5 = hashlib.md5(query_str.encode('utf-8')).hexdigest()
        sign = hashlib.sha1(data_md5.encode('utf-8')).hexdigest()
        
        return {
            'User-Agent': self.ua,
            'Accept': 'application/json, text/plain, */*',
            'sign': sign,
            't': t,
            'deviceid': str(uuid.uuid4()),
            'Referer': f"{self.home_url}/",
            'Origin': self.home_url
        }

    def format_remarks(self, item):
        status = str(
            item.get('vodRemarks') or 
            item.get('remarks') or 
            item.get('vodSerial') or 
            item.get('serial') or 
            item.get('msg') or ''
        ).strip()
        raw_score = item.get('vodDoubanScore') or item.get('vodScore') or item.get('score') or ''
        score_str = str(raw_score).strip()
        score = score_str if score_str not in ('', '0', '0.0', 'None') else ''

        if status and score:
            return f"{status} ✨ {score}"
        elif score:
            return f"✨ {score}"
        return status

    def normalize_list(self, data_list):
        vod_list = []
        for i in (data_list or []):
            vod_list.append({
                'vod_id': str(i.get('vodId', '')),
                'vod_name': i.get('vodName', ''),
                'vod_pic': i.get('vodPic', ''),
                # 'vod_year': str(i.get('vodPubdate') or '').strip().replace('-', '')[2:],
                'vod_remarks': self.format_remarks(i)
            })
        return vod_list

    def homeContent(self, filter):
        classes = []
        filters = {}
        try:
            c_res = requests.get(f"{self.home_url}/api/mw-movie/anonymous/get/filer/type", headers=self.get_headers(), timeout=8).json()
            for k in c_res.get('data', []):
                if k.get('typeName') not in ('体育直播', '體育直播'):
                    classes.append({'type_name': k.get('typeName'), 'type_id': str(k.get('typeId'))})

            f_res = requests.get(f"{self.home_url}/api/mw-movie/anonymous/v1/get/filer/list", headers=self.get_headers(), timeout=8).json()
            f_data = f_res.get('data', {})
            base_sort = [
                {"n": "最近更新", "v": "1"},
                {"n": "添加时间", "v": "2"},
                {"n": "人气高低", "v": "3"},
                {"n": "评分高低", "v": "4"}
            ]
            for tid, d in f_data.items():
                arr = [
                    {"key": "area", "name": "地区", "value": [{"n": i['itemText'].replace('中国', ''), "v": i['itemText']} for i in d.get('districtList', [])]},
                    {"key": "year", "name": "年份", "value": [{"n": i['itemText'], "v": i['itemText']} for i in d.get('yearList', [])]},
                    {"key": "sort", "name": "排序", "value": list(base_sort)}
                ]
                if d.get('plotList'):
                    arr.insert(1, {"key": "v_class", "name": "剧情", "value": [{"n": i['itemText'], "v": i['itemText']} for i in d.get('plotList', [])]})
                if str(tid) == '88' and arr:
                    arr.pop(0)
                filters[str(tid)] = arr
        except Exception as e:
            print(f"Home Error: {e}")
        return {'class': classes, 'filters': filters}

    def homeVideoContent(self):
        raw_list = []
        try:
            r1 = requests.get(f"{self.home_url}/api/mw-movie/anonymous/v1/home/all/list", headers=self.get_headers(), timeout=8).json()
            data1 = r1.get('data', {})
            for k in data1:
                if isinstance(data1[k], dict) and data1[k].get('list'):
                    raw_list.extend(data1[k]['list'])

            r2 = requests.get(f"{self.home_url}/api/mw-movie/anonymous/home/hotSearch", headers=self.get_headers(), timeout=8).json()
            if isinstance(r2.get('data'), list):
                raw_list.extend(r2['data'])
        except Exception as e:
            print(f"HomeVod Error: {e}")
        return {'list': self.normalize_list(raw_list)}

    def categoryContent(self, cid, page, filter, ext):
        if isinstance(ext, str) and ext:
            try:
                import json
                ext = json.loads(ext)
            except Exception:
                ext = {}

        params = {
            'area': ext.get('area', ''),
            'lang': ext.get('lang', ''),
            'pageNum': str(page),
            'pageSize': '24',
            'type': ext.get('type', ''),
            'type1': str(cid),
            'v_class': ext.get('v_class', ''),
            'year': ext.get('year', '')
        }
        
        if ext.get('sort'):
            params['sort'] = ext.get('sort')
            params['sortBy'] = '1'

        try:
            # 確保按鍵名排序並過濾空值，避免簽名與網址參數順序不一致
            clean_params = {k: str(v) for k, v in sorted(params.items()) if v is not None and v != ''}
            query_str = '&'.join([f"{k}={v}" for k, v in clean_params.items()])
            url = f"{self.home_url}/api/mw-movie/anonymous/video/list?{query_str}"
            
            res = requests.get(url, headers=self.get_headers(clean_params), timeout=10).json()
            data = res.get('data', {})
            vod_list = self.normalize_list(data.get('list', []))
            total = int(data.get('total', 9999))
            
            return {
                'list': vod_list,
                'page': int(page),
                'pagecount': (total + 23) // 24,
                'limit': 24,
                'total': total
            }
        except Exception as e:
            print(f"Category Error: {e}")
            return {'list': [], 'page': int(page)}

    def detailContent(self, did):
        vid = str(did[0])
        try:
            res = requests.get(f"{self.home_url}/api/mw-movie/anonymous/video/detail?id={vid}", headers=self.get_headers({'id': vid}), timeout=10).json()
            data = res.get('data', {})
            if not data:
                return {'list': [{'vod_id': vid, 'vod_name': '加载失败', 'vod_play_url': ''}]}

            eps = data.get('episodeList', [])
            if not eps:
                play_url = f"{data.get('vodName')}${vid}@@1"
            elif len(eps) == 1:
                play_url = f"{data.get('vodName')}${vid}@@{eps[0]['nid']}"
            else:
                play_url = '#'.join([f"{(ep.get('name') or '').strip() or '第' + str(ep['nid']) + '集'}${vid}@@{ep['nid']}" for ep in eps])

            video = {
                'type_name': data.get('typeName', ''),
                'vod_id': vid,
                'vod_name': data.get('vodName', ''),
                'vod_remarks': self.format_remarks(data),
                'vod_year': data.get('vodYear', ''),
                'vod_area': data.get('vodArea', ''),
                'vod_actor': data.get('vodActor', ''),
                'vod_director': data.get('vodDirector', ''),
                'vod_content': data.get('vodContent', ''),
                'vod_play_from': '金牌影院',
                'vod_play_url': play_url
            }
            return {'list': [video]}
        except Exception as e:
            print(f"Detail Error: {e}")
            return {'list': []}

    def searchContent(self, key, quick, page='1'):
        params = {'keyword': key, 'pageNum': str(page), 'pageSize': '8', 'sourceCode': '1'}
        try:
            query_str = '&'.join([f"{k}={v}" for k, v in params.items()])
            url = f"{self.home_url}/api/mw-movie/anonymous/video/searchByWord?{query_str}"
            res = requests.get(url, headers=self.get_headers(params), timeout=10).json()
            raw_list = res.get('data', {}).get('result', {}).get('list', [])
            return {'list': self.normalize_list(raw_list), 'page': int(page)}
        except Exception as e:
            print(f"Search Error: {e}")
            return {'list': []}

    def playerContent(self, flag, pid, vipFlags):
        vid, nid = pid.split('@@')
        params = {'clientType': '1', 'id': vid, 'nid': nid}
        try:
            url = f"{self.home_url}/api/mw-movie/anonymous/v2/video/episode/url?clientType=1&id={vid}&nid={nid}"
            res = requests.get(url, headers=self.get_headers(params), timeout=10).json()
            urls = []
            for item in res.get('data', {}).get('list', []):
                urls.extend([item.get('resolutionName', '默认'), item.get('url', '')])
            return {
                'parse': 0,
                'url': urls,
                'header': {
                    'User-Agent': self.ua,
                    'Origin': self.home_url,
                    'Referer': f"{self.home_url}/"
                }
            }
        except Exception as e:
            print(f"Play Error: {e}")
            return {'parse': 0, 'url': self.error_url}

    def isVideoFormat(self, url): pass
    def manualVideoCheck(self): pass
    def localProxy(self, params): pass
    def destroy(self): pass
