"""武汉船舶职业技术学院 - Flask应用主程序"""
from flask import Flask, render_template

app = Flask(__name__)

NAV_ITEMS = [
    {'name': '首页', 'active': True},
    {'name': '学校概况', 'active': False},
    {'name': '机构设置', 'active': False},
    {'name': '教学科研', 'active': False},
    {'name': '招生就业', 'active': False},
    {'name': '学生工作', 'active': False},
    {'name': '校园生活', 'active': False},
    {'name': '国际合作', 'active': False},
]

BANNERS = [
    {'title': '欢迎访问武汉船舶职业技术学院', 'subtitle': 'WUHAN SHIPBUILDING VOCATIONAL & TECHNICAL COLLEGE'},
    {'title': '厚德博学 强技报国', 'subtitle': '培养高素质技术技能人才'},
    {'title': '国家示范性高职院校', 'subtitle': '国家"双高计划"建设单位'},
]

FOCUS_NEWS = {
    'title': '【头条】我校荣获国家职业教育先进单位',
    'content': '近日，教育部公布了2026年度国家职业教育先进单位名单，我校凭借卓越的办学成果和良好的社会声誉成功入选...',
    'date': '2026-05-06',
}

SCHOOL_NEWS = [
    {'title': '我校召开2026年教育教学工作会议', 'date': '2026-05-05'},
    {'title': '校领导赴企业开展调研交流', 'date': '2026-05-04'},
    {'title': '我校与多家知名企业签订合作协议', 'date': '2026-05-03'},
    {'title': '第五届校园科技文化艺术节圆满闭幕', 'date': '2026-05-02'},
    {'title': '我校学生在全国职业技能大赛中获佳绩', 'date': '2026-05-01'},
]

NOTICES = [
    {'title': '关于2026年暑假放假安排的通知', 'date': '2026-05-05', 'type': '通知'},
    {'title': '关于举办2026年校园招聘会报名的通知', 'date': '2026-05-04', 'type': '公告'},
    {'title': '关于2026年国家奖学金评审结果的公示', 'date': '2026-05-03', 'type': '公示'},
    {'title': '关于图书馆暑期开放时间的通知', 'date': '2026-05-02', 'type': '通知'},
    {'title': '关于2026年秋季学期招生章程的公布', 'date': '2026-05-01', 'type': '公告'},
]

QUICK_LINKS = [
    {'name': '教务系统', 'icon': '📚'},
    {'name': '图书馆', 'icon': '📖'},
    {'name': '邮箱系统', 'icon': '✉️'},
    {'name': '网上办公', 'icon': '💻'},
    {'name': '招生信息网', 'icon': '🎓'},
    {'name': '就业信息网', 'icon': '💼'},
]

FEATURES = [
    {
        'title': '船舶制造技术专业群',
        'content': '国家示范性专业群、国家"双高计划"专业群，具有深厚的行业背景和办学实力',
        'icon': '🚢',
    },
    {
        'title': '产教融合校企合作',
        'content': '与中船重工、中船集团等知名企业合作，建立产教融合、校企合作的育人模式',
        'icon': '🏭',
    },
    {
        'title': '国际交流合作',
        'content': '与多个国家的高校和企业开展合作，为学生搭建国际化发展平台',
        'icon': '🌐',
    },
]

FRIEND_LINKS = [
    '教育部', '湖北省教育厅', '武汉市教育委员会',
    '中国船舶集团', '全国职业院校',
]

FOOTER = {
    'name': '武汉船舶职业技术学院',
    'address': '湖北省武汉市武汉经济开发区车城南路9号',
    'zip': '430000',
    'phone': '027-84578555',
    'fax': '027-84578556',
    'email': 'wspc@wspc.edu.cn',
}


@app.route('/')
def index():
    return render_template(
        'index.html',
        nav_items=NAV_ITEMS,
        banners=BANNERS,
        focus_news=FOCUS_NEWS,
        school_news=SCHOOL_NEWS,
        notices=NOTICES,
        quick_links=QUICK_LINKS,
        features=FEATURES,
        friend_links=FRIEND_LINKS,
        footer=FOOTER,
    )


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
