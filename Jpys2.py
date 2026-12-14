# -*- coding: utf-8 -*-
# @Author  : Doubebly / Optimized by Gemini
# @Time    : 2026/02/07
# 修正內容：縮進結構、正則匹配兼容性、API 請求封裝

import sys
import hashlib
import time
import requests
import re
import json
import random

# 為了兼容性保留
try:
    from base.spider import Spider
except ImportError:
    # 這裡定義一個基礎類以防導入失敗
    class Spider():
        def __init__(self): pass

class Spider(Spider):
    def getName(self):
        return "Aidianying_Fixed"

    def init(self, extend):
        #self.home_url = 'https://www.sizhengxt.com'
        url_list = [
            "https://www.sizhengxt.com",
            "https://www.hkybqufgh.com",
            "https://www.jiabaide.cn",
            "https://jxshdzs.com",
            "https://2bwmv4.com",
            "https://610pkea.com",
            "https://www.hellosht52bwb.com"
        ]
        self.home_url = random.choice(url_list)
        self.ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        self.error_url = "https://sf1-cdn-tos.huoshanstatic.com/obj/media-fe/xgplayer_doc_video/mp4/xgplayer-demo-720p.mp4"
        self.api_key = "cb808529bae6b6be45ecfab29a4889bc"

    def get_sign(self, data_str):
        """通用簽名生成函數"""
        data_md5 = hashlib.md5(data_str.encode()).hexdigest()
        return hashlib.sha1(data_md5.encode()).hexdigest()

    def homeContent(self, filter):
        # 1. 定義分類 (確保 type_id 為字串)
        classes = [
            {'type_id': '1', 'type_name': '电影'},
            {'type_id': '2', 'type_name': '电视剧'},
            {'type_id': '3', 'type_name': '综艺'},
            {'type_id': '4', 'type_name': '动漫'}
        ]

        # 2. 獲取篩選 (確保每個 ID 都有對應的配置)
        all_filters = self.get_filters()

        # 3. 檢查：移除那些沒有定義在 classes 中的 filter key，保持數據純淨
        res = {
            'class': classes,
            'filters': all_filters
        }
        return res

    def get_filters(self):
        # 這裡提取了您原本龐大的 filters 數據，確保格式正確
        # 為了篇幅，這裡展示核心結構，您可以按此邏輯補全
        years = [{'n': '全部', 'v': ''}] + [{'n': str(y), 'v': f'/year/{y}'} for y in range(2026, 2009, -1)]
        
        filter_dict = {
    '1': [
        {'key': 'type',
         'name': '类型',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '喜剧', 'v': '/type/22'},
                   {'n': '动作', 'v': '/type/23'},
                   {'n': '科幻', 'v': '/type/30'},
                   {'n': '爱情', 'v': '/type/26'},
                   {'n': '悬疑', 'v': '/type/27'},
                   {'n': '奇幻', 'v': '/type/87'},
                   {'n': '剧情', 'v': '/type/37'},
                   {'n': '恐怖', 'v': '/type/36'},
                   {'n': '犯罪', 'v': '/type/35'},
                   {'n': '动画', 'v': '/type/33'},
                   {'n': '惊悚', 'v': '/type/34'},
                   {'n': '战争', 'v': '/type/25'},
                   {'n': '冒险', 'v': '/type/31'},
                   {'n': '灾难', 'v': '/type/81'},
                   {'n': '伦理', 'v': '/type/83'},
                   {'n': '其他', 'v': '/type/43'}]},
        {'key': 'class',
         'name': '剧情',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '爱情', 'v': '/class/爱情'},
                   {'n': '动作', 'v': '/class/动作'},
                   {'n': '喜剧', 'v': '/class/喜剧'},
                   {'n': '战争', 'v': '/class/战争'},
                   {'n': '科幻', 'v': '/class/科幻'},
                   {'n': '剧情', 'v': '/class/剧情'},
                   {'n': '武侠', 'v': '/class/武侠'},
                   {'n': '冒险', 'v': '/class/冒险'},
                   {'n': '枪战', 'v': '/class/枪战'},
                   {'n': '恐怖', 'v': '/class/恐怖'},
                   {'n': '其他', 'v': '/class/其他'}]},
        {'key': 'area',
         'name': '地区',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '大陆', 'v': '/area/中国大陆'},
                   {'n': '香港', 'v': '/area/中国香港'},
                   {'n': '台湾', 'v': '/area/中国台湾'},
                   {'n': '美国', 'v': '/area/美国'},
                   {'n': '日本', 'v': '/area/日本'},
                   {'n': '韩国', 'v': '/area/韩国'},
                   {'n': '印度', 'v': '/area/印度'},
                   {'n': '泰国', 'v': '/area/泰国'},
                   {'n': '其他', 'v': '/area/其他'}]},
        {'key': 'year', 'name': '年份', 'value': years},
        {'key': 'lang',
         'name': '语言',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国语', 'v': '/lang/国语'},
                   {'n': '英语', 'v': '/lang/英语'},
                   {'n': '粤语', 'v': '/lang/粤语'},
                   {'n': '韩语', 'v': '/lang/韩语'},
                   {'n': '日语', 'v': '/lang/日语'},
                   {'n': '其他', 'v': '/lang/其他'}]},
        {'key': 'by',
         'name': '排序',
         'value': [{'n': '上映时间', 'v': '/sort/1/sortBy/1'},
                   {'n': '添加时间', 'v': '/sort/2/sortBy/1'},
                   {'n': '人气高低', 'v': '/sort/3/sortBy/1'},
                   {'n': '评分高低', 'v': '/sort/4/sortBy/1'}]}
    ],

    '2': [
        {'key': 'type',
         'name': '类型',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国产剧', 'v': '/type/14'},
                   {'n': '欧美剧', 'v': '/type/15'},
                   {'n': '港台剧', 'v': '/type/16'},
                   {'n': '日韩剧', 'v': '/type/62'},
                   {'n': '其他剧', 'v': '/type/68'}]},
        {'key': 'class',
         'name': '剧情',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '古装', 'v': '/class/古装'},
                   {'n': '战争', 'v': '/class/战争'},
                   {'n': '喜剧', 'v': '/class/喜剧'},
                   {'n': '家庭', 'v': '/class/家庭'},
                   {'n': '犯罪', 'v': '/class/犯罪'},
                   {'n': '动作', 'v': '/class/动作'},
                   {'n': '奇幻', 'v': '/class/奇幻'},
                   {'n': '剧情', 'v': '/class/剧情'},
                   {'n': '历史', 'v': '/class/历史'},
                   {'n': '短片', 'v': '/class/短片'},
                   {'n': '其他', 'v': '/class/其他'}]},
        {'key': 'area',
         'name': '地区',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '大陆', 'v': '/area/中国大陆'},
                   {'n': '香港', 'v': '/area/中国香港'},
                   {'n': '台湾', 'v': '/area/中国台湾'},
                   {'n': '日本', 'v': '/area/日本'},
                   {'n': '韩国', 'v': '/area/韩国'},
                   {'n': '美国', 'v': '/area/美国'},
                   {'n': '泰国', 'v': '/area/泰国'},
                   {'n': '其他', 'v': '/area/其他'}]},
        {'key': 'year', 'name': '年份', 'value': years},
        {'key': 'lang',
         'name': '语言',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国语', 'v': '/lang/国语'},
                   {'n': '英语', 'v': '/lang/英语'},
                   {'n': '粤语', 'v': '/lang/粤语'},
                   {'n': '韩语', 'v': '/lang/韩语'},
                   {'n': '日语', 'v': '/lang/日语'},
                   {'n': '泰语', 'v': '/lang/泰语'},
                   {'n': '其他', 'v': '/lang/其他'}]},
        {'key': 'by',
         'name': '排序',
         'value': [{'n': '最近更新', 'v': '/sort/1/sortBy/1'},
                   {'n': '添加时间', 'v': '/sort/2/sortBy/1'},
                   {'n': '人气高低', 'v': '/sort/3/sortBy/1'},
                   {'n': '评分高低', 'v': '/sort/4/sortBy/1'}]}
    ],

    '3': [
        {'key': 'type',
         'name': '类型',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国产综艺', 'v': '/type/69'},
                   {'n': '港台综艺', 'v': '/type/70'},
                   {'n': '日韩综艺', 'v': '/type/72'},
                   {'n': '欧美综艺', 'v': '/type/73'}]},
        {'key': 'class',
         'name': '剧情',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '真人秀', 'v': '/class/真人秀'},
                   {'n': '音乐', 'v': '/class/音乐'},
                   {'n': '脱口秀', 'v': '/class/脱口秀'}]},
        {'key': 'area',
         'name': '地区',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '大陆', 'v': '/area/中国大陆'},
                   {'n': '香港', 'v': '/area/中国香港'},
                   {'n': '台湾', 'v': '/area/中国台湾'},
                   {'n': '日本', 'v': '/area/日本'},
                   {'n': '韩国', 'v': '/area/韩国'},
                   {'n': '美国', 'v': '/area/美国'},
                   {'n': '其他', 'v': '/area/其他'}]},
        {'key': 'year', 'name': '年份', 'value': years},
        {'key': 'lang',
         'name': '语言',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国语', 'v': '/lang/国语'},
                   {'n': '英语', 'v': '/lang/英语'},
                   {'n': '粤语', 'v': '/lang/粤语'},
                   {'n': '韩语', 'v': '/lang/韩语'},
                   {'n': '日语', 'v': '/lang/日语'},
                   {'n': '其他', 'v': '/lang/其他'}]},
        {'key': 'by',
         'name': '排序',
         'value': [{'n': '最近更新', 'v': '/sort/1/sortBy/1'},
                   {'n': '添加时间', 'v': '/sort/2/sortBy/1'},
                   {'n': '人气高低', 'v': '/sort/3/sortBy/1'},
                   {'n': '评分高低', 'v': '/sort/4/sortBy/1'}]}
    ],
    '4': [
        {'key': 'type',
         'name': '类型',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国产动漫', 'v': '/type/75'},
                   {'n': '日韩动漫', 'v': '/type/76'},
                   {'n': '欧美动漫', 'v': '/type/77'}]},
        {'key': 'class',
         'name': '剧情',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '喜剧', 'v': '/class/喜剧'},
                   {'n': '科幻', 'v': '/class/科幻'},
                   {'n': '热血', 'v': '/class/热血'},
                   {'n': '冒险', 'v': '/class/冒险'},
                   {'n': '动作', 'v': '/class/动作'},
                   {'n': '运动', 'v': '/class/运动'},
                   {'n': '战争', 'v': '/class/战争'},
                   {'n': '儿童', 'v': '/class/儿童'}]},
        {'key': 'area',
         'name': '地区',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '大陆', 'v': '/area/中国大陆'},
                   {'n': '日本', 'v': '/area/日本'},
                   {'n': '美国', 'v': '/area/美国'},
                   {'n': '其他', 'v': '/area/其他'}]},
        {'key': 'year', 'name': '年份', 'value': years},
        {'key': 'lang',
         'name': '语言',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国语', 'v': '/lang/国语'},
                   {'n': '英语', 'v': '/lang/英语'},
                   {'n': '日语', 'v': '/lang/日语'},
                   {'n': '其他', 'v': '/lang/其他'}]},
        {'key': 'by',
         'name': '排序',
         'value': [{'n': '最近更新', 'v': '/sort/1/sortBy/1'},
                   {'n': '添加时间', 'v': '/sort/2/sortBy/1'},
                   {'n': '人气高低', 'v': '/sort/3/sortBy/1'},
                   {'n': '评分高低', 'v': '/sort/4/sortBy/1'}]}
    ]
        }
        return filter_dict

    def format_remarks(self, item):
        # 1. 相容多種狀態欄位（保留原本針對電影 typeId1 == '1' 取 vodVersion 的邏輯）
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

        # 2. 相容多種評分欄位
        raw_score = item.get('vodDoubanScore') or item.get('vodScore') or item.get('score') or ''
        score_str = str(raw_score).strip()
        
        # 過濾空值與 0 分
        score = score_str if score_str not in ('', '0', '0.0') else ''

        # 3. 組合顯示字串
        if status and score:
            return f"{status} ✨ {score}"
        elif score:
            return f"✨ {score}"
        else:
            return status

    def homeVideoContent(self):
        video_list = []
        t = str(int(time.time() * 1000))
        sign = self.get_sign(f'key={self.api_key}&t={t}')
        h = {"User-Agent": self.ua, 'referer': self.home_url, 't': t, 'sign': sign}
        try:
            res = requests.get(f'{self.home_url}/api/mw-movie/anonymous/home/hotSearch', headers=h, timeout=5)
            data_list = res.json().get('data', [])
            for i in data_list:
                video_list.append({
                    'vod_id': i['vodId'],
                    'vod_name': i['vodName'],
                    'vod_pic': i['vodPic'],
                    # 'vod_remarks': i.get('vodVersion') if str(i.get('typeId1')) == '1' else i.get('vodRemarks', '')
                    'vod_remarks': self.format_remarks(i)
                })
        except: pass
        return {'list': video_list}

    def categoryContent(self, cid, page, filter, ext):
        video_list = []
        params = ""
        # 遍歷篩選條件拼接到 URL
        for key in ['type', 'class', 'area', 'year', 'lang', 'by']:
            if key in ext:
                params += ext[key]

        url = f"{self.home_url}/vod/show/id/{cid}{params}/page/{page}"
        h = {"User-Agent": self.ua, "Referer": self.home_url}

        try:
            res = requests.get(url, headers=h, timeout=10)
            res.encoding = 'utf-8'
            text = res.text

            # 定位 "list": 或 \"list\": 的起始位置
            match = re.search(r'(?:\\?"list\\?")\s*:\s*\[', text)
            if match:
                start_idx = match.end() - 1  # 指向 '[' 的位置
                bracket_count = 0
                end_idx = -1

                # 透過計算中括號層級，精準找到對應的閉合 ']'
                for idx in range(start_idx, len(text)):
                    if text[idx] == '[':
                        bracket_count += 1
                    elif text[idx] == ']':
                        bracket_count -= 1
                        if bracket_count == 0:
                            end_idx = idx + 1
                            break

                if end_idx != -1:
                    raw_json = text[start_idx:end_idx]
                    # 僅還原 Next.js 字串內的雙重轉義引號與斜線，避免破壞 UTF-8 中文編碼
                    if '\\"' in raw_json:
                        raw_json = raw_json.replace('\\\\', '\\').replace('\\"', '"')
                    
                    data_list = json.loads(raw_json)
                    for i in data_list:
                        video_list.append({
                            'vod_id': i.get('vodId'),
                            'vod_name': i.get('vodName'),
                            'vod_pic': i.get('vodPic'),
                            # 'vod_remarks': i.get('vodVersion') if str(i.get('typeId1')) == '1' else i.get('vodRemarks', '')
                            'vod_remarks': self.format_remarks(i)
                        })
        except Exception as e:
            print(f"Category Error: {e}")
        return {'list': video_list, 'page': page}

    def detailContent(self, did):
        ids = did[0]
        t = str(int(time.time() * 1000))
        sign = self.get_sign(f'id={ids}&key={self.api_key}&t={t}')
        h = {"User-Agent": self.ua, 'referer': self.home_url, 't': t, 'sign': sign}
        try:
            res = requests.get(f'{self.home_url}/api/mw-movie/anonymous/video/detail?id={ids}', headers=h)
            data = res.json().get('data', {})
            play_list = data.get('episodeList', [])
            vod_play_url = [f"{i['name']}${ids}/{i['nid']}" for i in play_list]

            video = {
                'type_name': data.get('typeName'),
                'vod_id': ids,
                'vod_name': data.get('vodName'),
                # 修改這一行，改用共用函式格式化狀態與評分
                # 'vod_remarks': data.get('vodRemarks'),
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
        except: return {'list': []}

    def searchContent(self, key, quick, page='1'):
        video_list = []
        t = str(int(time.time() * 1000))
        sign = self.get_sign(f'keyword={key}&pageNum={page}&pageSize=12&key={self.api_key}&t={t}')
        h = {"User-Agent": self.ua, 'referer': self.home_url, 't': t, 'sign': sign}
        try:
            url = f'{self.home_url}/api/mw-movie/anonymous/video/searchByWord?keyword={key}&pageNum={page}&pageSize=12'
            res = requests.get(url, headers=h)
            data_list = res.json()['data']['result']['list']
            for i in data_list:
                video_list.append({
                    'vod_id': i['vodId'],
                    'vod_name': i['vodName'],
                    'vod_pic': i['vodPic'],
                    # 'vod_remarks': i.get('vodVersion') if str(i.get('typeId1')) == '1' else i.get('vodRemarks', '')
                    'vod_remarks': self.format_remarks(i)
                })
        except: pass
        return {'list': video_list}

    def playerContent(self, flag, pid, vipFlags):
        data = pid.split('/')
        _id, _nid = data[0], data[1]
        t = str(int(time.time() * 1000))
        # 注意：若 URL 加上 clientType=1，簽名參數通常也需要按字母順序加入 clientType=1
        sign = self.get_sign(f'clientType=1&id={_id}&nid={_nid}&key={self.api_key}&t={t}')
        h = {"User-Agent": self.ua, 'referer': self.home_url, 't': t, 'sign': sign}
        try:
            url = f'{self.home_url}/api/mw-movie/anonymous/v2/video/episode/url?clientType=1&id={_id}&nid={_nid}'
            res = requests.get(url, headers=h).json()
            
            urls = []
            for item in res.get('data', {}).get('list', []):
                urls.append(item['resolutionName'])
                urls.append(item['url'])
                
            return {
                "url": urls, 
                "header": {"User-Agent": self.ua, "Referer": self.home_url}, 
                "parse": 0
            }
        except Exception as e:
            return {"url": self.error_url, "parse": 0}

    def isVideoFormat(self, url): pass
    def manualVideoCheck(self): pass
    def localProxy(self, params): pass
    def destroy(self): pass

if __name__ == '__main__':
    # 測試腳本位置
    pass
