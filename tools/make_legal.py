# 영어·간체·번체 이용약관 / 개인정보처리방침 만들기 (한국어 원본은 terms.html, privacy.html 를 직접 고친다)
# 사용법: python make_legal.py  -> ../terms.en.html, ../privacy.en.html, ... 6개
import os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MAIL = '<a href="mailto:duntaegi@gmail.com">duntaegi@gmail.com</a>'

L = {
'en': dict(
  html='en', app='Tokyo Restrooms', back='Back to the app', date='Effective: December 1, 2026',
  terms_t='Terms of Use', privacy_t='Privacy Policy',
  terms=f'''<h2>1. The service</h2>
<p>Tokyo Restrooms is a free app that shows where you can find public restrooms, train stations, convenience stores, supermarkets and public offices in Tokyo's 23 wards. Place data is based on information collected by OpenStreetMap contributors.</p>
<h2>2. Accuracy</h2>
<p>Places, opening hours and facility details may differ from reality. Some places may be closed or gone, so please also check signs on site. The operator is not responsible for any inconvenience or loss caused by information in the app.</p>
<h2>3. Photo rules</h2>
<p>Photos you upload are visible to other users. Please follow these rules.</p>
<ul>
<li>Only upload <b>photos that show a restroom is there</b>, such as the entrance or signs.</li>
<li>Do not upload photos showing <b>the inside of a restroom or stall, or anyone's face or body</b>.</li>
<li>Do not upload obscene or violent images, images meant to harass or offend, ads, or other people's work.</li>
<li>Photos that break these rules may be removed without notice, and that device may be blocked from posting photos and votes.</li>
<li>By uploading, you allow your photo to be shown in this app. You can delete your own photos at any time.</li>
</ul>
<h2>4. Reports and blocking</h2>
<ul>
<li>Tap a photo to report it. A photo is hidden right away after 3 reports, and the operator reviews it within 24 hours.</li>
<li>You can hide photos from a user with "Hide this user".</li>
<li>The operator may block users who break the rules.</li>
</ul>
<h2>5. Votes and corrections</h2>
<p>Please vote "Yes/No" and send corrections based on what you actually saw. Sending the same thing repeatedly as a prank may get you blocked.</p>
<h2>6. Changes</h2>
<p>If these terms change, we'll let you know in the app and on this page in advance.</p>
<h2>7. Contact</h2>
<p>Email: {MAIL}</p>''',
  privacy=f'''<p>Tokyo Restrooms ("the app") helps people visiting Tokyo find a nearby restroom. The app has no sign-up and does not collect your name, phone number or email address. This page explains what information the app handles and how.</p>
<h2>1. Information we handle</h2>
<table>
<tr><th>Information</th><th>When</th><th>How it's used</th></tr>
<tr><td>Current location</td><td>When you tap "My location"</td><td>Used <b>only on your device</b> to find nearby places. It is never sent to a server or stored.</td></tr>
<tr><td>Anonymous ID</td><td>The first time you vote "Yes/No" or send a photo or report</td><td>A random number created for each device. It limits each device to one vote and lets you delete your own photos.</td></tr>
<tr><td>Votes (Yes/No)</td><td>When you vote</td><td>Shown to other users as counts per place, with the time of the last check.</td></tr>
<tr><td>Photos</td><td>When you upload</td><td>Visible to other users. Location data in the photo (EXIF) is removed on your device before upload.</td></tr>
<tr><td>Corrections and photo reports</td><td>When you send them</td><td>Seen only by the operator and deleted once handled.</td></tr>
<tr><td>Device storage</td><td>While you use the app</td><td>Settings such as your filters, language and votes are saved only on your device.</td></tr>
</table>
<h2>2. Why we use it</h2>
<ul>
<li>To show nearby restrooms and walking times</li>
<li>To let users confirm whether a restroom really exists (votes, photos)</li>
<li>To fix wrong information and remove photos that break the rules</li>
</ul>
<h2>3. How long we keep it</h2>
<p>Votes and photos are kept while the app is in operation. Corrections and reports are deleted as soon as they are handled. If the app shuts down, all information will be deleted without delay.</p>
<h2>4. Service providers (processing and overseas transfer)</h2>
<p>The app does not run its own servers and uses the following services.</p>
<table>
<tr><th>Provider</th><th>Role</th><th>Location</th></tr>
<tr><td>Google LLC (Firebase)</td><td>Stores votes, photos and reports; issues anonymous IDs</td><td>Tokyo, Japan (asia-northeast1)</td></tr>
<tr><td>GitHub, Inc.</td><td>Serves the app files</td><td>USA and others</td></tr>
<tr><td>OpenFreeMap</td><td>Serves map images</td><td>Europe and others</td></tr>
</table>
<p>When map images and app files are loaded, information needed for internet communication (such as your IP address) may be sent to those servers. The app does not use advertising or analytics tools.</p>
<h2>5. Your rights</h2>
<ul>
<li>You can delete your own photos at any time by tapping them.</li>
<li>You can change your vote by tapping the other option.</li>
<li>To request access to or deletion of other information, contact us below. Because the data is anonymous, we can only handle requests to the extent we can identify the device.</li>
</ul>
<h2>6. Children</h2>
<p>The app does not knowingly collect information from children under 14.</p>
<h2>7. Security</h2>
<p>Data is only sent over encrypted connections (HTTPS). Security rules prevent anyone from changing or deleting other people's votes and photos.</p>
<h2>8. Contact</h2>
<p>Operator: Tokyo Restrooms team<br>Email: {MAIL}</p>
<h2>9. Changes</h2>
<p>If this policy changes, we'll let you know in the app and on this page in advance.</p>'''),
'zh-CN': dict(
  html='zh-Hans', app='东京找厕所', back='返回应用', date='生效日期：2026年12月1日',
  terms_t='使用条款', privacy_t='隐私政策',
  terms=f'''<h2>1. 服务内容</h2>
<p>“东京找厕所”是一款免费应用，显示东京23区内公共厕所、车站、便利店、超市和政府机构的位置。地点信息基于OpenStreetMap贡献者收集的资料。</p>
<h2>2. 信息的准确性</h2>
<p>地点、开放时间和设施信息可能与实际情况不同。有些地方可能已关闭或不存在，请同时留意现场的指示。对于因应用信息造成的不便或损失，运营者不承担责任。</p>
<h2>3. 上传照片的规则</h2>
<p>你上传的照片会对其他用户公开。请遵守以下规则。</p>
<ul>
<li>只能上传入口、标志、指示牌等<b>能证明这里有洗手间的照片</b>。</li>
<li>不得上传拍到<b>洗手间内部、隔间内或他人脸部、身体</b>的照片。</li>
<li>不得上传色情或暴力照片、骚扰或令人不适的照片、广告或他人的作品。</li>
<li>违规照片可能会在不另行通知的情况下被删除，该设备也可能无法再上传照片和投票。</li>
<li>上传即表示你同意照片在本应用内展示。你可以随时删除自己上传的照片。</li>
</ul>
<h2>4. 举报与屏蔽</h2>
<ul>
<li>点开照片即可“举报”。被举报3次的照片会立即隐藏，运营者会在24小时内处理。</li>
<li>不想看到某人的照片时，可以点“不看此人”。</li>
<li>运营者可以屏蔽违规用户。</li>
</ul>
<h2>5. 投票与纠错</h2>
<p>请根据实际去过的情况投票“有/没有”和提交纠错。恶意重复提交相同内容可能会被屏蔽。</p>
<h2>6. 条款变更</h2>
<p>条款如有变更，我们会提前在应用内和本页面通知。</p>
<h2>7. 联系方式</h2>
<p>邮箱：{MAIL}</p>''',
  privacy=f'''<p>“东京找厕所”（以下简称“本应用”）帮助来东京旅行的人找到附近的洗手间。本应用无需注册，不会收集你的姓名、电话号码或邮箱等信息。以下说明本应用如何处理各类信息。</p>
<h2>1. 处理的信息</h2>
<table>
<tr><th>信息</th><th>何时</th><th>用途</th></tr>
<tr><td>当前位置</td><td>点击“我的位置”时</td><td><b>仅在设备内</b>用于计算附近地点，不会上传到服务器，也不会保存。</td></tr>
<tr><td>匿名识别号</td><td>首次投票“有/没有”或提交照片、举报时</td><td>每台设备随机生成的号码，用于保证每台设备只能投一票，并让你可以删除自己上传的照片。</td></tr>
<tr><td>投票（有/没有）</td><td>你投票时</td><td>以各地点的票数和最后确认时间的形式向其他用户显示。</td></tr>
<tr><td>照片</td><td>你上传时</td><td>对其他用户公开。照片中的位置信息（EXIF）会在上传前于设备上删除。</td></tr>
<tr><td>纠错、照片举报</td><td>你提交时</td><td>仅运营者可见，处理后即删除。</td></tr>
<tr><td>设备存储</td><td>使用应用时</td><td>筛选条件、语言、投票记录等设置只保存在你的设备上。</td></tr>
</table>
<h2>2. 使用目的</h2>
<ul>
<li>显示附近的洗手间和步行时间</li>
<li>让用户互相确认洗手间是否真的存在（投票、照片）</li>
<li>修正错误信息，删除违规照片</li>
</ul>
<h2>3. 保存期限</h2>
<p>投票和照片在应用运营期间保存。纠错和举报处理后立即删除。应用停止运营时，所有信息将立即删除。</p>
<h2>4. 委托处理与境外传输</h2>
<p>本应用不自建服务器，使用以下服务。</p>
<table>
<tr><th>服务商</th><th>用途</th><th>所在地</th></tr>
<tr><td>Google LLC（Firebase）</td><td>保存投票、照片、举报，发放匿名识别号</td><td>日本东京（asia-northeast1）</td></tr>
<tr><td>GitHub, Inc.</td><td>提供应用文件</td><td>美国等</td></tr>
<tr><td>OpenFreeMap</td><td>提供地图图像</td><td>欧洲等</td></tr>
</table>
<p>加载地图和应用文件时，网络通信所需的信息（如IP地址）可能会发送到上述服务器。本应用不使用广告或分析工具。</p>
<h2>5. 用户的权利</h2>
<ul>
<li>你可以随时点开自己上传的照片并删除。</li>
<li>点另一个选项即可更改投票。</li>
<li>如需查看或删除其他信息，请通过下方联系方式告诉我们。由于是匿名信息，我们只能在可确认设备的范围内处理。</li>
</ul>
<h2>6. 儿童</h2>
<p>本应用不会刻意收集未满14岁儿童的信息。</p>
<h2>7. 安全措施</h2>
<p>数据只通过加密连接（HTTPS）传输。安全规则可防止他人修改或删除别人的投票和照片。</p>
<h2>8. 联系方式</h2>
<p>运营者：东京找厕所运营团队<br>邮箱：{MAIL}</p>
<h2>9. 政策变更</h2>
<p>本政策如有变更，我们会提前在应用内和本页面通知。</p>'''),
'zh-TW': dict(
  html='zh-Hant', app='東京找廁所', back='返回應用程式', date='生效日期：2026年12月1日',
  terms_t='使用條款', privacy_t='隱私權政策',
  terms=f'''<h2>1. 服務內容</h2>
<p>「東京找廁所」是一款免費應用程式，顯示東京23區內公共廁所、車站、便利商店、超市和公家機關的位置。地點資訊以OpenStreetMap貢獻者蒐集的資料為基礎。</p>
<h2>2. 資訊的正確性</h2>
<p>地點、開放時間和設施資訊可能與實際情況不同。有些地方可能已關閉或不存在，請一併留意現場的指示。對於因應用程式資訊造成的不便或損失，營運者不負任何責任。</p>
<h2>3. 上傳照片的規則</h2>
<p>你上傳的照片會對其他使用者公開。請遵守以下規則。</p>
<ul>
<li>只能上傳入口、標誌、指示牌等<b>能證明這裡有洗手間的照片</b>。</li>
<li>不得上傳拍到<b>洗手間內部、隔間內或他人臉部、身體</b>的照片。</li>
<li>不得上傳色情或暴力照片、騷擾或令人不適的照片、廣告或他人的作品。</li>
<li>違規照片可能會在未經通知的情況下被刪除，該裝置也可能無法再上傳照片和投票。</li>
<li>上傳即表示你同意照片在本應用程式內顯示。你可以隨時刪除自己上傳的照片。</li>
</ul>
<h2>4. 檢舉與封鎖</h2>
<ul>
<li>點開照片即可「檢舉」。被檢舉3次的照片會立即隱藏，營運者會在24小時內處理。</li>
<li>不想看到某人的照片時，可以點「不看此人」。</li>
<li>營運者可以封鎖違規使用者。</li>
</ul>
<h2>5. 投票與回報錯誤</h2>
<p>請依照實際去過的情況投票「有／沒有」和回報錯誤。惡意重複送出相同內容可能會被封鎖。</p>
<h2>6. 條款變更</h2>
<p>條款如有變更，我們會事先在應用程式內和本頁面通知。</p>
<h2>7. 聯絡方式</h2>
<p>電子郵件：{MAIL}</p>''',
  privacy=f'''<p>「東京找廁所」（以下簡稱「本應用程式」）協助來東京旅遊的人找到附近的洗手間。本應用程式無需註冊，不會蒐集你的姓名、電話號碼或電子郵件等資訊。以下說明本應用程式如何處理各類資訊。</p>
<h2>1. 處理的資訊</h2>
<table>
<tr><th>資訊</th><th>何時</th><th>用途</th></tr>
<tr><td>目前位置</td><td>點選「我的位置」時</td><td><b>僅在裝置內</b>用於計算附近地點，不會上傳到伺服器，也不會儲存。</td></tr>
<tr><td>匿名識別碼</td><td>首次投票「有／沒有」或送出照片、檢舉時</td><td>每台裝置隨機產生的號碼，用來確保每台裝置只能投一票，並讓你可以刪除自己上傳的照片。</td></tr>
<tr><td>投票（有／沒有）</td><td>你投票時</td><td>以各地點的票數和最後確認時間的形式向其他使用者顯示。</td></tr>
<tr><td>照片</td><td>你上傳時</td><td>對其他使用者公開。照片中的位置資訊（EXIF）會在上傳前於裝置上刪除。</td></tr>
<tr><td>錯誤回報、照片檢舉</td><td>你送出時</td><td>僅營運者可見，處理後即刪除。</td></tr>
<tr><td>裝置儲存空間</td><td>使用應用程式時</td><td>篩選條件、語言、投票紀錄等設定只儲存在你的裝置上。</td></tr>
</table>
<h2>2. 使用目的</h2>
<ul>
<li>顯示附近的洗手間和步行時間</li>
<li>讓使用者互相確認洗手間是否真的存在（投票、照片）</li>
<li>修正錯誤資訊，刪除違規照片</li>
</ul>
<h2>3. 保存期限</h2>
<p>投票和照片在應用程式營運期間保存。錯誤回報和檢舉處理後立即刪除。應用程式停止營運時，所有資訊將立即刪除。</p>
<h2>4. 委託處理與境外傳輸</h2>
<p>本應用程式不自行架設伺服器，使用以下服務。</p>
<table>
<tr><th>服務商</th><th>用途</th><th>所在地</th></tr>
<tr><td>Google LLC（Firebase）</td><td>儲存投票、照片、檢舉，發放匿名識別碼</td><td>日本東京（asia-northeast1）</td></tr>
<tr><td>GitHub, Inc.</td><td>提供應用程式檔案</td><td>美國等</td></tr>
<tr><td>OpenFreeMap</td><td>提供地圖圖像</td><td>歐洲等</td></tr>
</table>
<p>載入地圖和應用程式檔案時，網路通訊所需的資訊（如IP位址）可能會傳送到上述伺服器。本應用程式不使用廣告或分析工具。</p>
<h2>5. 使用者的權利</h2>
<ul>
<li>你可以隨時點開自己上傳的照片並刪除。</li>
<li>點另一個選項即可變更投票。</li>
<li>如需查閱或刪除其他資訊，請透過下方聯絡方式告訴我們。由於是匿名資訊，我們只能在可確認裝置的範圍內處理。</li>
</ul>
<h2>6. 兒童</h2>
<p>本應用程式不會刻意蒐集未滿14歲兒童的資訊。</p>
<h2>7. 安全措施</h2>
<p>資料只透過加密連線（HTTPS）傳輸。安全規則可防止他人修改或刪除別人的投票和照片。</p>
<h2>8. 聯絡方式</h2>
<p>營運者：東京找廁所營運團隊<br>電子郵件：{MAIL}</p>
<h2>9. 政策變更</h2>
<p>本政策如有變更，我們會事先在應用程式內和本頁面通知。</p>'''),
}

PAGE = '''<!doctype html>
<html lang="{html}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title} · {app}</title>
<link rel="icon" href="icon-192.png">
<link rel="stylesheet" href="legal.css">
</head>
<body>
<main>
<h1>{title}</h1>
<p class="date">{date}</p>

{body}

<p class="back"><a href="./">{back}</a> · <a href="{other_file}">{other_t}</a></p>
</main>
</body>
</html>
'''
for lang, d in L.items():
    for kind, other in (('terms', 'privacy'), ('privacy', 'terms')):
        html = PAGE.format(html=d['html'], title=d[kind + '_t'], app=d['app'], date=d['date'], body=d[kind], back=d['back'],
                           other_file='%s.%s.html' % (other, lang), other_t=d[other + '_t'])
        open(os.path.join(ROOT, '%s.%s.html' % (kind, lang)), 'w', encoding='utf-8').write(html)
print('ok')
