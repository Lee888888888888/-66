import re
import urllib.request

# 订阅网址列表
URLS = [
    "https://bestcf.pages.dev/xinyitang3/ipv4.txt",
    "https://raw.githubusercontent.com/LancelotRar/best-cf-ips/refs/heads/main/best-cf-ip-collected.txt",
    "https://bestcf.pages.dev/cfyes/ipv4.txt",
    "https://bestcf.pages.dev/s5gy/jp.txt",
    "https://bestcf.pages.dev/s5gy/tw.txt",
    "https://bestcf.pages.dev/tiancheng2/tw.txt",
    "https://bestcf.pages.dev/uouin/all.txt",
    "https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/main/Export/Clash/GLOBAL/BLACK_VLESS_RUS_clash_global.yaml",
]

# 国家/地区关键词映射表（ISO 3166-1 两位代码 -> 关键词，全部大写）
REGION_KEYWORDS = {
    # ===== 东亚 =====
    "CN": ["CN", "中国", "CHINA", "大陆"],
    "HK": ["HK", "香港", "HONGKONG", "HONG KONG"],
    "TW": ["TW", "台湾", "台灣", "TAIWAN"],
    "MO": ["MO", "澳门", "澳門", "MACAU", "MACAO"],
    "JP": ["JP", "日本", "JAPAN", "东京", "大阪", "TOKYO", "OSAKA"],
    "KR": ["KR", "韩国", "韓國", "首尔", "KOREA", "SEOUL"],
    "KP": ["KP", "朝鲜", "NORTH KOREA"],
    "MN": ["MN", "蒙古", "MONGOLIA"],

    # ===== 东南亚 =====
    "SG": ["SG", "新加坡", "SINGAPORE"],
    "MY": ["MY", "马来西亚", "MALAYSIA"],
    "TH": ["TH", "泰国", "THAILAND"],
    "VN": ["VN", "越南", "VIETNAM"],
    "PH": ["PH", "菲律宾", "PHILIPPINES"],
    "ID": ["ID", "印度尼西亚", "印尼", "INDONESIA"],
    "KH": ["KH", "柬埔寨", "CAMBODIA"],
    "LA": ["LA", "老挝", "LAOS"],
    "MM": ["MM", "缅甸", "MYANMAR"],
    "BN": ["BN", "文莱", "BRUNEI"],
    "TL": ["TL", "东帝汶", "TIMOR-LESTE"],

    # ===== 南亚 =====
    "IN": ["IN", "印度", "INDIA"],
    "PK": ["PK", "巴基斯坦", "PAKISTAN"],
    "BD": ["BD", "孟加拉", "BANGLADESH"],
    "LK": ["LK", "斯里兰卡", "SRI LANKA"],
    "NP": ["NP", "尼泊尔", "NEPAL"],
    "BT": ["BT", "不丹", "BHUTAN"],
    "MV": ["MV", "马尔代夫", "MALDIVES"],
    "AF": ["AF", "阿富汗", "AFGHANISTAN"],

    # ===== 中亚 / 高加索 =====
    "KZ": ["KZ", "哈萨克斯坦", "KAZAKHSTAN"],
    "UZ": ["UZ", "乌兹别克斯坦", "UZBEKISTAN"],
    "KG": ["KG", "吉尔吉斯斯坦", "KYRGYZSTAN"],
    "TJ": ["TJ", "塔吉克斯坦", "TAJIKISTAN"],
    "TM": ["TM", "土库曼斯坦", "TURKMENISTAN"],
    "GE": ["GE", "格鲁吉亚", "GEORGIA"],
    "AM": ["AM", "亚美尼亚", "ARMENIA"],
    "AZ": ["AZ", "阿塞拜疆", "AZERBAIJAN"],

    # ===== 西亚 / 中东 =====
    "AE": ["AE", "UAE", "阿联酋", "迪拜", "DUBAI", "UNITED ARAB EMIRATES"],
    "SA": ["SA", "沙特", "沙特阿拉伯", "SAUDI ARABIA"],
    "QA": ["QA", "卡塔尔", "QATAR"],
    "KW": ["KW", "科威特", "KUWAIT"],
    "BH": ["BH", "巴林", "BAHRAIN"],
    "OM": ["OM", "阿曼", "OMAN"],
    "YE": ["YE", "也门", "YEMEN"],
    "IQ": ["IQ", "伊拉克", "IRAQ"],
    "IR": ["IR", "伊朗", "IRAN"],
    "IL": ["IL", "以色列", "ISRAEL"],
    "JO": ["JO", "约旦", "JORDAN"],
    "LB": ["LB", "黎巴嫩", "LEBANON"],
    "SY": ["SY", "叙利亚", "SYRIA"],
    "PS": ["PS", "巴勒斯坦", "PALESTINE"],
    "TR": ["TR", "土耳其", "TURKEY", "TÜRKIYE", "TURKIYE"],
    "CY": ["CY", "塞浦路斯", "CYPRUS"],

    # ===== 欧洲 =====
    "GB": ["GB", "UK", "英国", "UNITED KINGDOM", "ENGLAND", "LONDON", "伦敦"],
    "IE": ["IE", "爱尔兰", "IRELAND"],
    "DE": ["DE", "德国", "GERMANY", "FRANKFURT", "法兰克福"],
    "FR": ["FR", "法国", "FRANCE", "PARIS", "巴黎"],
    "NL": ["NL", "荷兰", "NETHERLANDS", "HOLLAND"],
    "BE": ["BE", "比利时", "BELGIUM"],
    "LU": ["LU", "卢森堡", "LUXEMBOURG"],
    "CH": ["CH", "瑞士", "SWITZERLAND"],
    "AT": ["AT", "奥地利", "AUSTRIA"],
    "LI": ["LI", "列支敦士登", "LIECHTENSTEIN"],
    "IT": ["IT", "意大利", "ITALY"],
    "ES": ["ES", "西班牙", "SPAIN"],
    "PT": ["PT", "葡萄牙", "PORTUGAL"],
    "AD": ["AD", "安道尔", "ANDORRA"],
    "MC": ["MC", "摩纳哥", "MONACO"],
    "SM": ["SM", "圣马力诺", "SAN MARINO"],
    "VA": ["VA", "梵蒂冈", "VATICAN"],
    "MT": ["MT", "马耳他", "MALTA"],
    "SE": ["SE", "瑞典", "SWEDEN"],
    "NO": ["NO", "挪威", "NORWAY"],
    "FI": ["FI", "芬兰", "FINLAND"],
    "DK": ["DK", "丹麦", "DENMARK"],
    "IS": ["IS", "冰岛", "ICELAND"],
    "EE": ["EE", "爱沙尼亚", "ESTONIA"],
    "LV": ["LV", "拉脱维亚", "LATVIA"],
    "LT": ["LT", "立陶宛", "LITHUANIA"],
    "PL": ["PL", "波兰", "POLAND"],
    "CZ": ["CZ", "捷克", "CZECHIA", "CZECH REPUBLIC"],
    "SK": ["SK", "斯洛伐克", "SLOVAKIA"],
    "HU": ["HU", "匈牙利", "HUNGARY"],
    "RO": ["RO", "罗马尼亚", "ROMANIA"],
    "BG": ["BG", "保加利亚", "BULGARIA"],
    "GR": ["GR", "希腊", "GREECE"],
    "HR": ["HR", "克罗地亚", "CROATIA"],
    "SI": ["SI", "斯洛文尼亚", "SLOVENIA"],
    "RS": ["RS", "塞尔维亚", "SERBIA"],
    "BA": ["BA", "波黑", "波斯尼亚", "BOSNIA"],
    "ME": ["ME", "黑山", "MONTENEGRO"],
    "MK": ["MK", "北马其顿", "MACEDONIA"],
    "AL": ["AL", "阿尔巴尼亚", "ALBANIA"],
    "XK": ["XK", "科索沃", "KOSOVO"],
    "MD": ["MD", "摩尔多瓦", "MOLDOVA"],
    "UA": ["UA", "乌克兰", "UKRAINE"],
    "BY": ["BY", "白俄罗斯", "BELARUS"],
    "RU": ["RU", "俄罗斯", "俄国", "RUSSIA", "MOSCOW", "莫斯科"],

    # ===== 北美 / 中美 / 加勒比 =====
    "US": ["US", "美国", "USA", "UNITED STATES", "AMERICA"],
    "CA": ["CA", "加拿大", "CANADA"],
    "MX": ["MX", "墨西哥", "MEXICO"],
    "GT": ["GT", "危地马拉", "GUATEMALA"],
    "BZ": ["BZ", "伯利兹", "BELIZE"],
    "SV": ["SV", "萨尔瓦多", "EL SALVADOR"],
    "HN": ["HN", "洪都拉斯", "HONDURAS"],
    "NI": ["NI", "尼加拉瓜", "NICARAGUA"],
    "CR": ["CR", "哥斯达黎加", "COSTA RICA"],
    "PA": ["PA", "巴拿马", "PANAMA"],
    "CU": ["CU", "古巴", "CUBA"],
    "JM": ["JM", "牙买加", "JAMAICA"],
    "HT": ["HT", "海地", "HAITI"],
    "DO": ["DO", "多米尼加", "DOMINICAN"],
    "PR": ["PR", "波多黎各", "PUERTO RICO"],
    "BS": ["BS", "巴哈马", "BAHAMAS"],
    "BB": ["BB", "巴巴多斯", "BARBADOS"],
    "TT": ["TT", "特立尼达和多巴哥", "TRINIDAD"],

    # ===== 南美 =====
    "BR": ["BR", "巴西", "BRAZIL"],
    "AR": ["AR", "阿根廷", "ARGENTINA"],
    "CL": ["CL", "智利", "CHILE"],
    "CO": ["CO", "哥伦比亚", "COLOMBIA"],
    "PE": ["PE", "秘鲁", "PERU"],
    "VE": ["VE", "委内瑞拉", "VENEZUELA"],
    "EC": ["EC", "厄瓜多尔", "ECUADOR"],
    "BO": ["BO", "玻利维亚", "BOLIVIA"],
    "PY": ["PY", "巴拉圭", "PARAGUAY"],
    "UY": ["UY", "乌拉圭", "URUGUAY"],
    "GY": ["GY", "圭亚那", "GUYANA"],
    "SR": ["SR", "苏里南", "SURINAME"],

    # ===== 大洋洲 =====
    "AU": ["AU", "澳大利亚", "澳洲", "AUSTRALIA", "SYDNEY", "悉尼"],
    "NZ": ["NZ", "新西兰", "NEW ZEALAND"],
    "FJ": ["FJ", "斐济", "FIJI"],
    "PG": ["PG", "巴布亚新几内亚", "PAPUA NEW GUINEA"],
    "GU": ["GU", "关岛", "GUAM"],
    "WS": ["WS", "萨摩亚", "SAMOA"],
    "TO": ["TO", "汤加", "TONGA"],
    "VU": ["VU", "瓦努阿图", "VANUATU"],
    "SB": ["SB", "所罗门群岛", "SOLOMON ISLANDS"],

    # ===== 非洲 =====
    "EG": ["EG", "埃及", "EGYPT"],
    "LY": ["LY", "利比亚", "LIBYA"],
    "TN": ["TN", "突尼斯", "TUNISIA"],
    "DZ": ["DZ", "阿尔及利亚", "ALGERIA"],
    "MA": ["MA", "摩洛哥", "MOROCCO"],
    "SD": ["SD", "苏丹", "SUDAN"],
    "SS": ["SS", "南苏丹", "SOUTH SUDAN"],
    "ET": ["ET", "埃塞俄比亚", "ETHIOPIA"],
    "ER": ["ER", "厄立特里亚", "ERITREA"],
    "DJ": ["DJ", "吉布提", "DJIBOUTI"],
    "SO": ["SO", "索马里", "SOMALIA"],
    "KE": ["KE", "肯尼亚", "KENYA"],
    "UG": ["UG", "乌干达", "UGANDA"],
    "TZ": ["TZ", "坦桑尼亚", "TANZANIA"],
    "RW": ["RW", "卢旺达", "RWANDA"],
    "BI": ["BI", "布隆迪", "BURUNDI"],
    "CD": ["CD", "刚果金", "刚果(金)", "DR CONGO"],
    "CG": ["CG", "刚果布", "刚果(布)", "CONGO"],
    "GA": ["GA", "加蓬", "GABON"],
    "CM": ["CM", "喀麦隆", "CAMEROON"],
    "NG": ["NG", "尼日利亚", "NIGERIA"],
    "GH": ["GH", "加纳", "GHANA"],
    "CI": ["CI", "科特迪瓦", "IVORY COAST"],
    "SN": ["SN", "塞内加尔", "SENEGAL"],
    "ML": ["ML", "马里", "MALI"],
    "BF": ["BF", "布基纳法索", "BURKINA FASO"],
    "NE": ["NE", "尼日尔", "NIGER"],
    "TD": ["TD", "乍得", "CHAD"],
    "MR": ["MR", "毛里塔尼亚", "MAURITANIA"],
    "GM": ["GM", "冈比亚", "GAMBIA"],
    "GN": ["GN", "几内亚", "GUINEA"],
    "SL": ["SL", "塞拉利昂", "SIERRA LEONE"],
    "LR": ["LR", "利比里亚", "LIBERIA"],
    "TG": ["TG", "多哥", "TOGO"],
    "BJ": ["BJ", "贝宁", "BENIN"],
    "AO": ["AO", "安哥拉", "ANGOLA"],
    "ZM": ["ZM", "赞比亚", "ZAMBIA"],
    "ZW": ["ZW", "津巴布韦", "ZIMBABWE"],
    "MW": ["MW", "马拉维", "MALAWI"],
    "MZ": ["MZ", "莫桑比克", "MOZAMBIQUE"],
    "MG": ["MG", "马达加斯加", "MADAGASCAR"],
    "MU": ["MU", "毛里求斯", "MAURITIUS"],
    "SC": ["SC", "塞舌尔", "SEYCHELLES"],
    "NA": ["NA", "纳米比亚", "NAMIBIA"],
    "BW": ["BW", "博茨瓦纳", "BOTSWANA"],
    "ZA": ["ZA", "南非", "SOUTH AFRICA"],
    "LS": ["LS", "莱索托", "LESOTHO"],
    "SZ": ["SZ", "斯威士兰", "ESWATINI", "SWAZILAND"],
    "CV": ["CV", "佛得角", "CAPE VERDE"],
    "GQ": ["GQ", "赤道几内亚", "EQUATORIAL GUINEA"],
    "CF": ["CF", "中非", "CENTRAL AFRICAN"],
    "KM": ["KM", "科摩罗", "COMOROS"],
    "ST": ["ST", "圣多美", "SAO TOME"],
}


def _compile(kw):
    """英文关键词要求前后不是字母（避免 ROMANIA 命中 OMAN），中文直接子串匹配。"""
    if kw.isascii():
        return re.compile(rf"(?<![A-Z]){re.escape(kw)}(?![A-Z])")
    return None


# 预编译：长关键词（全称/中文）和 2~3 位缩写分开处理
NAME_PATTERNS = []   # (code, keyword, compiled_or_None)
CODE_PATTERNS = []   # (code, compiled)
for _code, _kws in REGION_KEYWORDS.items():
    for _kw in _kws:
        if _kw.isascii() and len(_kw) <= 3:
            CODE_PATTERNS.append((_code, _compile(_kw)))
        else:
            NAME_PATTERNS.append((_code, _kw, _compile(_kw)))


def detect_region(text):
    """识别国家代码，识别不到返回 None。
    先匹配全称/中文，同时命中多个时取最长的（NORTH KOREA 优先于 KOREA，
    南苏丹优先于苏丹）；没有命中再匹配 HK、US 这类缩写。"""
    upper = text.upper()
    best_code, best_len = None, 0
    for code, kw, pat in NAME_PATTERNS:
        hit = pat.search(upper) if pat else (kw in upper)
        if hit and len(kw) > best_len:
            best_code, best_len = code, len(kw)
    if best_code:
        return best_code
    for code, pat in CODE_PATTERNS:
        if pat.search(upper):
            return code
    return None


all_cleaned_lines = []
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

if __name__ == "__main__":
    for url in URLS:
        try:
            print(f"正在抓取: {url}")
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as response:
                content = response.read().decode("utf-8")
                lines = content.splitlines()
                count = 0

                for line in lines:
                    if not line.strip() or line.startswith('#'):
                        continue

                    # 1. 清除零宽空格和不可见控制字符
                    for zc in ['\u200b', '\u200c', '\u200d', '\ufeff', '\u2003', '\u2002']:
                        line = line.replace(zc, '')

                    # 2. 按 # 分割为 IP:端口 和 后面部分
                    if '#' not in line:
                        continue
                    parts = line.split('#', 1)
                    ip_port = parts[0].strip()
                    tail = parts[1].strip()

                    # 3. 提取干净的基础名称
                    if '|' in tail:
                        base_name = tail.split('|')[0].strip()
                    else:
                        base_name = tail.strip()

                    if not base_name:
                        base_name = "Mia优选"

                    # 4. 智能匹配国家/地区代码
                    detected_region = detect_region(tail) or "OTH"

                    # 5. 单字母切碎情况的特殊兜底映射
                    if detected_region == "OTH":
                        if " |H|" in tail or " H " in tail: detected_region = "HK"
                        elif " |J|" in tail or " J " in tail: detected_region = "JP"
                        elif " |U|" in tail or " U " in tail: detected_region = "US"
                        elif " |S|" in tail or " S " in tail: detected_region = "SG"
                        elif " |T|" in tail or " T " in tail: detected_region = "TW"
                        elif " |K|" in tail or " K " in tail: detected_region = "KR"

                    # 6. 组装成标准格式: IP:Port#名称 |地区|
                    cleaned_line = f"{ip_port}#{base_name} |{detected_region}|"
                    all_cleaned_lines.append(cleaned_line)
                    count += 1

                print(f"成功处理 {url}，提取有效节点: {count} 个")
        except Exception as e:
            print(f"⚠️ 抓取或处理 {url} 失败（已跳过此网址）: {e}")

    # 保存最终合并结果
    with open("ipv4_cleaned.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(all_cleaned_lines))

    print(f"所有订阅源处理完毕！总计合并节点: {len(all_cleaned_lines)} 个")
