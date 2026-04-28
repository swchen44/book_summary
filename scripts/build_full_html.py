#!/usr/bin/env python3
"""
Build the full-text HTML for 逆思維 (Think Again) book club.
Reads 13 markdown chapter files, converts to styled HTML with images and footnotes.
"""
import re
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK_DIR = os.path.join(BASE_DIR, "逆思維")
OUTPUT = os.path.join(BASE_DIR, "逆思維-讀書會-全文.html")

# Ordered list of source files (preface through epilogue)
CHAPTERS = [
    ("A-4-序言.md", "preface", "序言", "序言", "開場"),
    ("A-6-01 傳教士、檢察官、政治人物及科學家走進你的心裡.md", "ch01", "Chapter 01", "傳教士、檢察官、政治人物及科學家走進你的心裡", "第一部：個人重新思考"),
    ("A-7-02 紙上談兵及冒牌貨：找出信心的甜蜜點.md", "ch02", "Chapter 02", "紙上談兵及冒牌貨：找出信心的甜蜜點", None),
    ("A-8-03 想法有誤的喜悅：不相信你所想的一切快感.md", "ch03", "Chapter 03", "想法有誤的喜悅：不相信你所想的一切快感", None),
    ("A-9-04 正向吵架俱樂部：建設性衝突的心理學.md", "ch04", "Chapter 04", "正向吵架俱樂部：建設性衝突的心理學", None),
    ("A-11-05 與敵人共舞：如何贏得辯論並影響他人.md", "ch05", "Chapter 05", "與敵人共舞：如何贏得辯論並影響他人", "第二部：影響他人重新思考"),
    ("A-12-06 棒球場上的仇恨：動搖刻板印象以消弭偏見.md", "ch06", "Chapter 06", "棒球場上的仇恨：動搖刻板印象以消弭偏見", None),
    ("A-13-07 疫苗溝通者及溫和的質問者：正確的聆聽方式如何帶給人們動機去改變.md", "ch07", "Chapter 07", "疫苗溝通者及溫和的質問者：正確的聆聽方式如何帶給人們動機去改變", None),
    ("A-15-08 劍拔弩張的對話：為我們的分歧討論消除對立.md", "ch08", "Chapter 08", "劍拔弩張的對話：為我們的分歧討論消除對立", "第三部：打造學習社群"),
    ("A-16-09 重寫教科書：教導學生質疑知識.md", "ch09", "Chapter 09", "重寫教科書：教導學生質疑知識", None),
    ("A-17-10 這不是我們一貫的做法：建立職場學習文化.md", "ch10", "Chapter 10", "這不是我們一貫的做法：建立職場學習文化", None),
    ("A-19-11 逃離狹窄視野：重新思考我們規劃最完善的職場及人生計畫.md", "ch11", "Chapter 11", "逃離狹窄視野：重新思考我們規劃最完善的職場及人生計畫", None),
    ("A-20-後記：帶來影響力的行動.md", "epilogue", "後記", "帶來影響力的行動", "結語"),
]


def read_md(filename):
    path = os.path.join(BOOK_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def split_body_and_footnotes(md_text):
    """Split on the --- separator. Everything before is body, after is footnotes."""
    # Remove the first line (## heading) since we render our own heading
    lines = md_text.strip().split("\n")
    # Skip the heading line(s)
    start = 0
    for i, line in enumerate(lines):
        if line.startswith("## "):
            start = i + 1
            break
    content = "\n".join(lines[start:]).strip()

    # Split on --- (footnote separator)
    parts = re.split(r'\n---\n', content, maxsplit=1)
    body = parts[0].strip()
    footnotes = parts[1].strip() if len(parts) > 1 else ""
    return body, footnotes


def convert_inline(text, ch_id):
    """Convert inline markdown to HTML."""
    # Images: ![[images/A-6-fig01.png]]
    text = re.sub(
        r'!\[\[images/(.*?)\]\]',
        r'<figure class="book-fig"><img src="逆思維/images/\1" alt="" loading="lazy"></figure>',
        text
    )
    # Bold: **text** → <mark class="hl">text</mark>
    text = re.sub(r'\*\*(.+?)\*\*', r'<mark class="hl">\1</mark>', text)
    # Footnote references: [^N] → superscript
    def fn_replace(m):
        n = m.group(1)
        return f'<sup class="fn-ref"><a href="#fn-{ch_id}-{n}" title="註 {n}">{n}</a></sup>'
    text = re.sub(r'\[\^(\d+)\]', fn_replace, text)
    return text


def body_to_html(body, ch_id):
    """Convert body text to HTML paragraphs."""
    paragraphs = re.split(r'\n\n+', body)
    html_parts = []
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        # Check if it's an image-only paragraph
        if re.match(r'^!\[\[images/', para) and para.count('\n') == 0:
            html_parts.append(convert_inline(para, ch_id))
        else:
            converted = convert_inline(para, ch_id)
            # Replace single newlines within a paragraph with <br> for multi-line quotes etc.
            # Actually for Chinese text, single newlines within a paragraph are rare; just join
            converted = converted.replace('\n', ' ')
            html_parts.append(f'<p>{converted}</p>')
    return "\n".join(html_parts)


def footnotes_to_html(footnotes, ch_id):
    """Convert footnote section to collapsible HTML."""
    if not footnotes:
        return ""
    # Parse footnote entries: lines starting with number + tab/spaces
    entries = []
    current = ""
    for line in footnotes.split("\n"):
        # Check if line starts a new footnote (number followed by content)
        m = re.match(r'^(\d+)\s+(.+)', line)
        if m:
            if current:
                entries.append(current)
            current = line
        else:
            if current and line.strip():
                current += " " + line.strip()
    if current:
        entries.append(current)

    if not entries:
        return ""

    items = []
    for entry in entries:
        m = re.match(r'^(\d+)\s+(.+)', entry)
        if m:
            num = m.group(1)
            text = m.group(2)
            items.append(f'<li id="fn-{ch_id}-{num}" class="fn-item"><span class="fn-num">{num}</span> {text}</li>')

    return f'''<details class="chapter-footnotes">
<summary>本章註釋（{len(items)} 則）</summary>
<ol class="fn-list">
{"".join(items)}
</ol>
</details>'''


def extract_epigraph(body):
    """Extract the opening quote (first 1-3 lines before main content, usually italic or short)."""
    lines = body.strip().split("\n")
    # The epigraph is typically the first non-empty lines before the first long paragraph
    epigraph_lines = []
    rest_start = 0
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            if epigraph_lines:
                rest_start = i + 1
                break
            continue
        # Epigraph lines are usually short (quotes + attribution)
        if len(stripped) < 200 and (i < 5):
            epigraph_lines.append(stripped)
        else:
            rest_start = i
            break

    if not epigraph_lines:
        return "", body

    epigraph_text = "\n".join(epigraph_lines)
    rest = "\n".join(lines[rest_start:]).strip()

    # Check if it looks like an epigraph (contains ——)
    if "——" in epigraph_text or "—" in epigraph_text:
        return epigraph_text, rest
    else:
        # Not an epigraph, return as body
        return "", body


def format_epigraph(text):
    """Format the epigraph with attribution."""
    if not text:
        return ""
    lines = text.strip().split("\n")
    quote_lines = []
    author = ""
    for line in lines:
        if line.strip().startswith("——") or line.strip().startswith("—"):
            author = line.strip().lstrip("—— ").lstrip("— ")
        else:
            quote_lines.append(line.strip())
    quote = "<br>".join(quote_lines)
    author_html = f'<span class="epi-author">— {author}</span>' if author else ""
    return f'<div class="epigraph">{quote}{author_html}</div>'


# ── Quick guide data (from previous HTML) ──
QUICK_GUIDES = {
    "preface": {
        "summary": [
            "1949 年曼恩峽谷大火中，消防隊長道奇靠「逃生火」的創新思維存活，而 12 名隊員因無法重新思考而喪生",
            "人類傾向「抓住並凍結」——我們更新衣物和手機，卻緊抓著 1995 年的觀念不放",
            "第一直覺謬誤：考試中修改答案的學生，成績通常會提升，但大多數人不敢改",
            "本書三大主軸：(1) 開啟自己的思維 (2) 鼓勵他人重新思考 (3) 打造終身學習社群",
        ],
        "engineer": "消防員緊抓工具不放的故事，就像我們在專案中緊抓「最初的技術選型」不放。當 legacy code 明顯已不適用，團隊卻因為沉沒成本和身份認同而拒絕遷移。道奇的逃生火 = 快速 spike 驗證全新方案。",
        "takeaway": [
            "定期檢視你「攜帶的工具」——哪些技術假設、流程慣例已經變成你的「笨重背包」？",
            "重新思考不需要天才——大多數時候，只要你願意放下手中的工具就夠了",
            "「重新思考」的能力可能比「思考」本身更重要",
        ],
        "quotes": [
            ("我們嘲笑別人還在使用 Windows 95，然而我們卻對自己在一九九五年就形成的看法緊抓不放。", ""),
        ],
    },
    "ch01": {
        "summary": [
            "黑莓機發明者以科學家思維崛起，卻以傳教士/檢察官思維衰落",
            "四種心智模式：傳教士（宣揚信念）、檢察官（證明別人錯）、政治人物（拉票）、科學家（測試假設）",
            "義大利新創實驗：科學家思維的團隊獲利是對照組的 40 倍",
            "重新思考循環：智識謙遜 → 懷疑 → 好奇 → 發現 → 謙遜",
            "確認偏誤和期許偏誤讓聰明人更難重新思考",
        ],
        "engineer": "在 code review 中，「傳教士模式」= 死守自己的實作方式；「檢察官模式」= 專挑別人 PR 的毛病。真正的進步來自「科學家模式」——把每個技術決策當假設，用 A/B test、metrics 來驗證。",
        "takeaway": ["下次技術討論時，問自己：我現在是在「宣教」還是在「做實驗」？", "如果知識是力量，知道我們不知道什麼則是智慧"],
        "quotes": [("我開始認為果斷的評價過高了……不過我保留改變心意的權利。", "")],
    },
    "ch02": {
        "summary": [
            "安通症候群：失明卻不知道自己失明——我們在知識上也有盲點",
            "達克效應：能力最差的人最容易過度自信",
            "自信的謙遜 = 對自己有信心 + 承認可能沒有正確的解決方案",
            "冒牌者症候群的三大好處：激勵更努力、更聰明地工作、更好的學習者",
        ],
        "engineer": "達克效應在工程團隊中很常見：剛學會某個框架的人最自信。Confident Humility 是最理想的 tech lead 特質——對自己的學習能力有信心，但對當前技術方案保持懷疑。",
        "takeaway": ["注意「愚蠢山」：一點知識是最危險的", "冒牌者症候群不是弱點——它是重新思考的觸發器"],
        "quotes": [("自負是無知加上信念。謙虛是具滲透性的濾網。傲慢是一片橡膠防護板。", "Tim Urban")],
    },
    "ch03": {
        "summary": [
            "諾貝爾獎得主康納曼對發現自己錯誤感到興奮",
            "極權自我：內心的獨裁者排除威脅信念的資訊",
            "脫離的兩種方式：把現在與過去分開，把看法與身分認同分開",
            "超級預測者每個問題更新預測 4 次（一般人 2 次）",
        ],
        "engineer": "在 postmortem 文化中我們坦承故障根因。但日常決策呢？超級預測者的方法很像 agile：不斷迭代、快速修正。把每個 technical decision 都附上「什麼情況下我會改變這個決定」的條件清單。",
        "takeaway": ["用價值而非看法定義身分——「我是追求真相的人」", "列出「什麼條件下我會改變這個決定」"],
        "quotes": [("我改變心意的速度，快到令我的同僚抓狂。我對想法的依附是暫時性的。", "Daniel Kahneman")],
    },
    "ch04": {
        "summary": [
            "萊特兄弟的秘密不是和諧——而是不斷爭吵",
            "兩種衝突：人際衝突（敵意）有害 vs. 任務衝突（理念碰撞）有益",
            "皮克斯《超人特攻隊》：導演找「海盜」組成異議網絡",
            "爭論「如何」而非「為何」更能啟動重新思考",
        ],
        "engineer": "異議網絡 = 你的 PR reviewer 應該是會真正挑戰你設計的人。關鍵區分：「你這段邏輯有問題」是任務衝突（好的）；「你寫的東西都很爛」是人際衝突（壞的）。",
        "takeaway": ["打造你的「異議網絡」", "沉默不是和諧，而是漠不關心"],
        "quotes": [("正向吵架俱樂部第一條守則：避免態度不佳的爭論。沉默是不尊重你觀點的價值。", "")],
    },
    "ch05": {
        "summary": [
            "辯論冠軍哈里許靠「找共同點」和「少而精論點」擊敗 IBM AI",
            "談判專家的五大差異：計畫共同點、論點少而精、避免攻防循環、多提問、評論過程",
            "鋼鐵人策略：先處理對方最有力的觀點",
            "辯論是舞蹈不是戰爭——最可能說服你的人是你自己",
        ],
        "engineer": "技術辯論中，最有效的不是堆砌效能數據。先承認對方方案的優點，只提出 1-2 個關鍵差異點，然後問「什麼條件下你會選我的方案？」。RFC / ADR 的寫作也一樣——少即是多。",
        "takeaway": ["先找共同點，再談分歧", "問「什麼樣的證據能改變你的看法？」比堆砌論據更有效"],
        "quotes": [("一場好的辯論不是戰爭，甚至不是拔河。它比較像是一支尚未編排的舞蹈。", "")],
    },
    "ch06": {
        "summary": [
            "黑人音樂家達洛與三K黨成員交友，說服 200+ 人離開仇恨團體",
            "成功方法：讓人反思偏見的武斷性——「如果你出生在對方家庭？」",
            "反事實思考：想像自己生在不同環境會相信什麼",
            "群際接觸效應：94% 研究顯示互動能減少成見",
        ],
        "engineer": "技術團隊的「部落主義」：前端 vs. 後端、iOS vs. Android。反事實思考很實用：「如果你第一份工作用 Python 而不是 Java，你的技術偏好會不會完全不同？」跨職能 pairing 就是工程界的「群際接觸」。",
        "takeaway": ["問自己：「如果出生在不同技術環境，我還會有同樣的偏好嗎？」", "打破刻板印象的最佳方式：面對面對話"],
        "quotes": [("我們活在太空時代，然而還是有很多人以石器時代的思維在思考。", "Daryl Davis")],
    },
    "ch07": {
        "summary": [
            "動機式晤談：不是告訴別人該做什麼，而是幫助他們找到自己的改變動機",
            "四大技巧：開放式問句、反應式傾聽、確認改變能力、總結",
            "疫苗溝通師用一小時的傾聽說服反疫苗母親接種",
            "翻正反射的陷阱：我們本能想提供答案，但人們需要的是同理心",
        ],
        "engineer": "工程師最常犯的溝通錯誤就是「翻正反射」——別人剛開口說問題，我們已經在腦中組裝解決方案了。1-on-1、mentoring 都需要動機式晤談：不是說「你應該用 X」，而是問「你遇到什麼困難？」",
        "takeaway": ["提高你的「問題 vs. 陳述」比例", "就算是魔鬼也喜歡有人聽他說"],
        "quotes": [("許多溝通者試圖讓自己看起來很聰明，但厲害的聆聽者比較有興趣讓對方感覺自己聰明。", "")],
    },
    "ch08": {
        "summary": [
            "將議題呈現為「多元觀點的複雜問題」，100% 受試者能在墮胎議題達成共識",
            "二元偏誤：我們把世界簡化為兩個陣營，但現實有灰色地帶",
            "複雜化是解藥：細微差異、警告語、可能性",
            "觀點尋求 > 觀點取替：別猜別人在想什麼，直接問",
        ],
        "engineer": "技術決策的二元偏誤：「monolith vs. microservice」——答案永遠是 It depends。RFC 文件中加入複雜化元素：「這個方案在 X 情境更好，但在 Y 情境不一定」。承認不確定性不會損害可信度，反而會增加。",
        "takeaway": ["抗拒把議題簡化為二選一", "當你在說「X 向來是好的」——你可能已加入觀念邪教"],
        "quotes": [("缺乏衝突不等於和諧，而是漠不關心。", "")],
    },
    "ch09": {
        "summary": [
            "教師故意發放 1940 年代教科書，讓學生發現「教科書也會錯」",
            "主動學習 vs. 講座：學生「喜歡」講座但從互動學習「學到」更多",
            "教育家朗恩讓學生畫四版以上草圖，透過評論課建立挑戰網絡",
            "好老師引進新思想，偉大的老師引進新的思考方式",
        ],
        "engineer": "「多版本草圖 + 評論課」就是工程界的 iterative design + design critique。不要只做講座式 tech talk，試試 mob programming、pair review。主動學習 > 被動聽講。",
        "takeaway": ["每年淘汰 20% 的舊做法，引進新實踐", "高品質意味著重新思考、重新工作、以及潤飾"],
        "quotes": [("教育不只是累積資訊，它是在持續修改草圖時所培養的習慣。", "")],
    },
    "ch10": {
        "summary": [
            "NASA 太空人頭盔漏水：沒人問「你怎麼知道？」",
            "挑戰者號和哥倫比亞號：績效文化壓制心理安全感",
            "心理安全感的悖論：回報更多錯誤，但實際犯的錯更少",
            "流程問責 vs. 結果問責：好過程 + 壞結果 = 聰明的實驗",
            "放棄「最佳典範」，持續尋找「更好的典範」",
        ],
        "engineer": "Blameless postmortem = 心理安全感的實踐。亞馬遜六頁備忘錄 = 流程問責。「你怎麼知道？」是最強大的 code review 問題。建議：(1) 領導者公開分享技術錯誤 (2) 用 decision log 記錄過程 (3) 獎勵發現問題的人。",
        "takeaway": ["「你怎麼知道？」——需要更常提出的問題", "壞過程 + 好結果 = 運氣，不是成功"],
        "quotes": [("要求證據是進步的敵人。", "")],
    },
    "ch11": {
        "summary": [
            "表弟雷恩花 16 年才發現神經外科不是他想要的——認同早閉 + 承諾升級",
            "「你長大想當什麼？」是最無用的問題——職業是你要做什麼，不是你要當什麼",
            "恆毅力的黑暗面：有時最好的恆毅力是轉身離去",
            "追求幸福可能是悲劇之源——意義比幸福更持久",
        ],
        "engineer": "軟體工程師容易陷入「認同早閉」：「我是 backend 工程師」。承諾升級在技術專案也很常見——投入 6 個月的重寫，明知方向錯了卻不敢叫停。每年問自己：我的 learning curve 是在上升還是已經平了？",
        "takeaway": ["安排每年兩次的職涯/人生檢查", "丟掉十年計畫，只計畫下一步"],
        "quotes": [("你長大想當什麼？彷彿長大是有限的。彷彿到了某個時候，你成為某種身分，然後就到此結束。", "Michelle Obama")],
    },
    "epilogue": {
        "summary": [
            "30 條重新思考的實踐建議，涵蓋個人、人際、組織三個層面",
            "羅斯福：「國家要求大膽又持續的實驗法」——科學家模式的總統",
            "超級預測者比一般人只多更新兩次就造成巨大差異",
            "即使重新思考沒有改變結論，我們也知道自己思考得更周全了",
        ],
        "engineer": "工程師最值得實踐的：以科學家方式思考、打造異議網絡、練習說服聆聽、放棄最佳典範、建立心理安全感、擁有重新思考計分卡、安排職涯檢查。",
        "takeaway": ["以科學家方式思考——把觀點當假設，用數據測試", "以價值而非看法定義身分"],
        "quotes": [("假如你不頻繁改變心意，你的想法就會常常出錯。", "Jeff Bezos")],
    },
}


def build_quick_guide(ch_id):
    """Build the collapsible quick-guide card for a chapter."""
    guide = QUICK_GUIDES.get(ch_id)
    if not guide:
        return ""

    summary_items = "".join(f"<li>{s}</li>" for s in guide["summary"])
    takeaway_items = "".join(f"<li>{t}</li>" for t in guide["takeaway"])
    quotes_html = ""
    for q, author in guide["quotes"]:
        a = f'<span class="qg-author">— {author}</span>' if author else ""
        quotes_html += f'<div class="qg-quote">&ldquo;{q}&rdquo;{a}</div>'

    return f'''<details class="quick-guide">
<summary class="qg-toggle">&#9733; 讀書會快速指南 — 摘要 / 工程師視角 / Takeaway / 金句</summary>
<div class="qg-body">
<div class="qg-section">
<div class="qg-label qg-blue">&#x1F4CB; 摘要</div>
<ul>{summary_items}</ul>
</div>
<div class="qg-section">
<div class="qg-label qg-purple">&#x1F527; 工程師視角</div>
<p class="qg-engineer">{guide["engineer"]}</p>
</div>
<div class="qg-section">
<div class="qg-label qg-green">&#x1F4A1; Takeaway</div>
<ul>{takeaway_items}</ul>
</div>
<div class="qg-section">
<div class="qg-label qg-red">&#x1F4AC; 金句</div>
{quotes_html}
</div>
</div>
</details>'''


def build_chapter_html(filename, ch_id, ch_num, title, group_label):
    """Build full HTML for one chapter."""
    md = read_md(filename)
    body, footnotes = split_body_and_footnotes(md)
    epigraph_text, body = extract_epigraph(body)
    epigraph_html = format_epigraph(epigraph_text)
    body_html = body_to_html(body, ch_id)
    footnotes_html = footnotes_to_html(footnotes, ch_id)
    quick_guide = build_quick_guide(ch_id)

    group_html = ""
    if group_label:
        group_html = f'<div class="part-label">{group_label}</div>'

    return f'''{group_html}
<section class="chapter" id="{ch_id}">
<div class="ch-num">{ch_num}</div>
<h2 class="ch-title">{title}</h2>
{epigraph_html}
{quick_guide}
<div class="ch-body">
{body_html}
</div>
{footnotes_html}
</section>
<hr class="ch-divider">'''


# ── Build full HTML ──

def build_nav():
    """Build sidebar navigation."""
    items = []
    for _, ch_id, ch_num, title, group_label in CHAPTERS:
        if group_label:
            items.append(f'<div class="nav-group">{group_label}</div>')
        short = title if len(title) < 20 else title[:18] + "…"
        items.append(f'<a class="nav-link" href="#{ch_id}">{ch_num}　{short}</a>')
    return "\n".join(items)


def build_page():
    nav_html = build_nav()
    chapters_html = "\n\n".join(
        build_chapter_html(f, cid, cnum, t, g) for f, cid, cnum, t, g in CHAPTERS
    )

    return f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>逆思維 Think Again — 全文閱讀</title>
<style>
:root {{
  --bg:#0f1117; --bg2:#1a1d27; --bg3:#1e2230; --nav-bg:#141720;
  --text:#e2e4e9; --text2:#9ca3b0; --text3:#6b7280;
  --accent:#f59e0b; --accent-dim:#b45309; --accent-bg:rgba(245,158,11,.08);
  --blue:#60a5fa; --green:#34d399; --purple:#a78bfa; --red:#f87171;
  --border:#2a2d3a; --r:12px; --max:720px;
  --zh:"Noto Sans TC","PingFang TC","Microsoft JhengHei","Hiragino Sans",sans-serif;
}}
*{{margin:0;padding:0;box-sizing:border-box}}
html{{scroll-behavior:smooth;font-size:16px}}
body{{background:var(--bg);color:var(--text);font-family:var(--zh);line-height:1.9;-webkit-font-smoothing:antialiased}}

/* ── Sidebar ── */
.sidebar{{position:fixed;top:0;left:0;width:270px;height:100vh;background:var(--nav-bg);border-right:1px solid var(--border);overflow-y:auto;z-index:100;padding:20px 0;transition:transform .3s}}
.sidebar-brand{{padding:0 18px 14px;font-size:14px;font-weight:700;color:var(--accent);letter-spacing:1px;border-bottom:1px solid var(--border);margin-bottom:6px}}
.nav-group{{padding:14px 18px 4px;font-size:11px;color:var(--text3);font-weight:600;letter-spacing:1px;text-transform:uppercase}}
.nav-link{{display:block;padding:6px 18px;color:var(--text2);text-decoration:none;font-size:12.5px;line-height:1.5;border-left:3px solid transparent;transition:all .2s}}
.nav-link:hover{{color:var(--text);background:rgba(255,255,255,.03)}}
.nav-link.active{{color:var(--accent);border-left-color:var(--accent);background:var(--accent-bg)}}
.hamburger{{display:none;position:fixed;top:14px;left:14px;z-index:200;width:42px;height:42px;background:var(--bg2);border:1px solid var(--border);border-radius:8px;cursor:pointer;align-items:center;justify-content:center}}
.hamburger span{{display:block;width:18px;height:2px;background:var(--text);margin:3px auto}}

/* ── Main ── */
.main{{margin-left:270px;padding:0 24px 120px}}

/* ── Hero ── */
.hero{{max-width:var(--max);margin:0 auto;padding:72px 0 56px;text-align:center}}
.hero-tag{{display:inline-block;padding:5px 14px;background:var(--accent-bg);color:var(--accent);font-size:12px;font-weight:600;border-radius:20px;margin-bottom:20px;letter-spacing:1px}}
.hero h1{{font-size:40px;font-weight:800;line-height:1.25;margin-bottom:6px}}
.hero h1 em{{color:var(--accent);font-style:normal}}
.hero .sub{{font-size:18px;color:var(--text2);margin-bottom:28px}}
.hero .meta{{font-size:13px;color:var(--text3);line-height:1.8}}
.hero .meta b{{color:var(--text2)}}

/* ── Part label ── */
.part-label{{max-width:var(--max);margin:64px auto 0;padding:10px 0;text-align:center;font-size:13px;font-weight:700;color:var(--accent);letter-spacing:3px;text-transform:uppercase;border-top:1px solid var(--border);border-bottom:1px solid var(--border)}}

/* ── Chapter ── */
.chapter{{max-width:var(--max);margin:0 auto;padding:56px 0 0}}
.ch-num{{font-size:12px;font-weight:700;color:var(--accent);letter-spacing:2px;text-transform:uppercase;margin-bottom:6px}}
.ch-title{{font-size:26px;font-weight:700;line-height:1.4;margin-bottom:16px}}
.ch-divider{{max-width:var(--max);margin:48px auto 0;border:none;border-top:1px solid var(--border)}}

/* ── Epigraph ── */
.epigraph{{font-style:italic;color:var(--text2);border-left:3px solid var(--accent-dim);padding:12px 20px;margin-bottom:28px;background:var(--accent-bg);border-radius:0 var(--r) var(--r) 0;font-size:15px;line-height:1.75}}
.epi-author{{display:block;font-style:normal;color:var(--text3);font-size:13px;margin-top:8px}}

/* ── Body text ── */
.ch-body p{{font-size:15.5px;line-height:1.9;margin-bottom:1.15em;color:var(--text)}}
.ch-body mark.hl{{background:rgba(245,158,11,.14);color:var(--accent);padding:1px 3px;border-radius:3px;font-weight:600;font-style:normal}}
.ch-body figure.book-fig{{text-align:center;margin:24px 0}}
.ch-body figure.book-fig img{{max-width:100%;border-radius:8px;border:1px solid var(--border)}}

/* ── Footnote refs ── */
.fn-ref{{font-size:11px;vertical-align:super;line-height:0}}
.fn-ref a{{color:var(--blue);text-decoration:none;padding:0 1px}}
.fn-ref a:hover{{text-decoration:underline}}

/* ── Chapter footnotes (collapsible) ── */
.chapter-footnotes{{margin-top:32px;border:1px solid var(--border);border-radius:var(--r);background:var(--bg2)}}
.chapter-footnotes summary{{padding:14px 20px;font-size:13px;font-weight:600;color:var(--accent);cursor:pointer;list-style:none;display:flex;align-items:center;gap:8px}}
.chapter-footnotes summary::before{{content:"▸";font-size:11px;transition:transform .2s;display:inline-block}}
.chapter-footnotes[open] summary::before{{transform:rotate(90deg)}}
.chapter-footnotes summary::-webkit-details-marker{{display:none}}
.fn-list{{padding:4px 20px 16px 20px;list-style:none}}
.fn-item{{font-size:13px;line-height:1.75;color:var(--text2);padding:8px 0;border-bottom:1px solid var(--border)}}
.fn-item:last-child{{border-bottom:none}}
.fn-num{{display:inline-block;min-width:22px;color:var(--accent);font-weight:600;font-size:12px}}

/* ── Quick guide (collapsible) ── */
.quick-guide{{margin-bottom:28px;border:1px solid var(--border);border-radius:var(--r);background:var(--bg2)}}
.qg-toggle{{padding:14px 20px;font-size:14px;font-weight:600;color:var(--accent);cursor:pointer;list-style:none;display:flex;align-items:center;gap:6px}}
.qg-toggle::-webkit-details-marker{{display:none}}
.qg-toggle::before{{content:"▸";font-size:11px;transition:transform .2s;display:inline-block}}
.quick-guide[open] .qg-toggle::before{{transform:rotate(90deg)}}
.qg-body{{padding:0 20px 20px}}
.qg-section{{margin-bottom:16px}}
.qg-section:last-child{{margin-bottom:0}}
.qg-label{{font-size:13px;font-weight:700;margin-bottom:8px;letter-spacing:.5px}}
.qg-blue{{color:var(--blue)}}.qg-purple{{color:var(--purple)}}.qg-green{{color:var(--green)}}.qg-red{{color:var(--red)}}
.qg-section ul{{padding-left:18px}}
.qg-section li{{font-size:14px;line-height:1.7;color:var(--text);margin-bottom:6px}}
.qg-section li::marker{{color:var(--text3)}}
.qg-engineer{{font-size:13px;line-height:1.8;color:var(--text2);background:rgba(167,139,250,.05);border-radius:8px;padding:12px 14px}}
.qg-quote{{font-size:14px;font-style:italic;color:var(--text);padding:8px 14px;border-left:3px solid var(--accent-dim);margin-bottom:8px;background:var(--accent-bg);border-radius:0 6px 6px 0}}
.qg-author{{font-style:normal;color:var(--text3);font-size:12px;margin-left:8px}}

/* ── Discussion ── */
.footer-sec{{max-width:var(--max);margin:72px auto 0;padding:40px 0;border-top:1px solid var(--border)}}
.footer-sec h2{{font-size:22px;margin-bottom:20px;color:var(--accent)}}
.disc-list{{list-style:none;padding:0}}
.disc-list li{{padding:10px 14px;margin-bottom:6px;background:var(--bg2);border-radius:8px;border-left:3px solid var(--accent);font-size:14px;line-height:1.7;color:var(--text)}}
.footer-info{{max-width:var(--max);margin:40px auto;text-align:center;color:var(--text3);font-size:12px;padding-bottom:40px}}

/* ── Responsive ── */
@media(max-width:900px){{
  .sidebar{{transform:translateX(-100%)}}
  .sidebar.open{{transform:translateX(0)}}
  .hamburger{{display:flex}}
  .main{{margin-left:0}}
  .hero h1{{font-size:30px}}
  .ch-title{{font-size:22px}}
}}
@media(max-width:600px){{
  .main{{padding:0 14px 80px}}
  .hero{{padding:64px 0 36px}}
}}

/* ── Scrollbar ── */
::-webkit-scrollbar{{width:5px}}
::-webkit-scrollbar-track{{background:var(--bg)}}
::-webkit-scrollbar-thumb{{background:var(--border);border-radius:3px}}
</style>
</head>
<body>

<button class="hamburger" onclick="document.querySelector('.sidebar').classList.toggle('open')" aria-label="Menu">
<span></span><span></span><span></span>
</button>

<nav class="sidebar">
<div class="sidebar-brand">逆思維 Think Again</div>
{nav_html}
</nav>

<div class="main">

<header class="hero">
<div class="hero-tag">Software Engineers Book Club &mdash; Full Text</div>
<h1>逆思維 <em>Think Again</em></h1>
<p class="sub">重新思考你以為你知道的一切</p>
<p class="meta">
<b>作者</b> Adam Grant &middot; <b>適用</b> 軟體工程師讀書會<br>
全文閱讀 &middot; 含 72 張圖片 &middot; 每章附快速指南與註釋
</p>
</header>

{chapters_html}

<section class="footer-sec" id="discussion">
<h2>讀書會討論問題</h2>
<ul class="disc-list">
<li>你在工作中最常進入哪種心智模式——傳教士、檢察官、政治人物還是科學家？</li>
<li>回想一次你「跟著計畫走」而不是重新思考的經歷。如果可以重來，你會在哪個時間點做出不同的決定？</li>
<li>你的團隊有異議網絡嗎？誰是你最信任的「思慮周全的批評者」？</li>
<li>分享一次你發現自己的技術判斷是錯的經歷。你當時的感受是什麼？</li>
<li>你團隊的文化更接近「績效文化」還是「學習文化」？有什麼做法可以推動學習文化？</li>
<li>你有沒有過「承諾升級」的經驗——明知專案方向不對，卻因為已經投入太多而不敢叫停？</li>
<li>「你怎麼知道？」這個問題在你的團隊中容易問出口嗎？什麼阻礙了這種提問？</li>
<li>如果你要做一次職涯檢查，你現在的學習曲線是上升還是平的？</li>
<li>書中哪個故事最觸動你？你打算如何把它應用在工作或生活中？</li>
<li>假如你能寫一封信給「剛入行的自己」，你會分享哪些「但願早知道」的事？</li>
</ul>
</section>

<div class="footer-info">
Made for Software Engineers Book Club &middot; 逆思維 Think Again by Adam Grant &middot; Full Text Edition
</div>

</div>

<script>
// Scroll spy
const secs=document.querySelectorAll('.chapter');
const links=document.querySelectorAll('.nav-link');
const obs=new IntersectionObserver(es=>{{
  es.forEach(e=>{{
    if(e.isIntersecting){{
      links.forEach(l=>l.classList.remove('active'));
      const a=document.querySelector('.nav-link[href="#'+e.target.id+'"]');
      if(a)a.classList.add('active');
    }}
  }});
}},{{rootMargin:'-20% 0px -60% 0px'}});
secs.forEach(s=>obs.observe(s));

// Mobile sidebar close on link click
links.forEach(l=>l.addEventListener('click',()=>{{
  if(innerWidth<=900)document.querySelector('.sidebar').classList.remove('open');
}}));
</script>
</body>
</html>'''


if __name__ == "__main__":
    html = build_page()
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Built: {OUTPUT}")
    print(f"Size: {len(html):,} bytes")
