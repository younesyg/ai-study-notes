from pathlib import Path
import sys

root = Path(sys.argv[1])
app_path = root / "web-ui" / "app.js"
html_path = root / "web-ui" / "index.html"
app = app_path.read_text(encoding="utf-8")
html = html_path.read_text(encoding="utf-8")

old = """const modelOptions={'gemini-account':[['auto','انتخاب خودکار CLI']], 'qwen-account':[['auto','مدل پیش‌فرض Qwen Code']], qwen:[['qwen-vl-plus','Qwen VL Plus · متن و تصویر'],['qwen-plus','Qwen Plus · متن'],['qwen-max','Qwen Max · متن']],gemini:[['gemini-2.5-flash','Gemini 2.5 Flash'],['gemini-2.5-pro','Gemini 2.5 Pro']],compatible:[['gpt-4.1-mini','GPT-4.1 mini']]};
$('provider').addEventListener('change',e=>{const p=e.target.value;$('model').innerHTML=(modelOptions[p]||[]).map(([v,t])=>`<option value="${v}">${t}</option>`).join('');$('baseUrl').disabled=p.endsWith('-account');$('apiKey').disabled=p.endsWith('-account');$('accountLogin').disabled=!p.endsWith('-account');$('accountHint').textContent=p==='qwen-account'?'ورود حساب Qwen فقط با اشتراک فعال Plus یا Pro در دسترس است.':'Gemini CLI از ورود رسمی Google برای حساب‌های فردی رایگان و پولی پشتیبانی می‌کند.'});
$('provider').dispatchEvent(new Event('change'));"""
new = """const QWEN_CLOUD_BASE='https://ap-southeast-1.maas.qwencloudapi.com/compatible-mode/v1';
const modelOptions={'gemini-account':[['auto','انتخاب خودکار Gemini CLI']],qwen:[['qwen4-max','Qwen 4 Max · متن و تصویر']],gemini:[['gemini-2.5-flash','Gemini 2.5 Flash'],['gemini-2.5-pro','Gemini 2.5 Pro']],compatible:[['gpt-4.1-mini','GPT-4.1 mini']]};
function isQwenCloud(){return $('provider').value==='qwen'}
function requireFreeQuotaConfirmation(){if(isQwenCloud()&&!$('qwenFreeOnly').checked){notice('برای جلوگیری از هزینه ناخواسته، ابتدا در QwenCloud گزینه Free quota only را برای مدل انتخابی فعال کن و سپس تأیید آن را در این صفحه علامت بزن.');return false}return true}
$('provider').addEventListener('change',e=>{const p=e.target.value;const account=p==='gemini-account';$('model').innerHTML=(modelOptions[p]||[]).map(([v,t])=>`<option value="${v}">${t}</option>`).join('');$('baseUrl').disabled=account||p==='qwen';$('apiKey').disabled=account;$('accountLogin').disabled=!account;$('accountStatus').disabled=!account;$('qwenSafety').hidden=p!=='qwen';$('accountHint').textContent=account?'Gemini CLI از ورود رسمی Google با حساب شخصی رایگان پشتیبانی می‌کند؛ سهمیه تابع محدودیت‌های Google است.':p==='qwen'?'اتصال QwenCloud با API Key و سهمیه رایگان منطقه Singapore انجام می‌شود. برای جلوگیری از هزینه، Free quota only باید در پنل QwenCloud فعال باشد.':'برای این روش، کلید API و نشانی سازگار با OpenAI لازم است.';if(p==='qwen')$('baseUrl').value=QWEN_CLOUD_BASE;else if($('baseUrl').value===QWEN_CLOUD_BASE)$('baseUrl').value=''});
$('provider').dispatchEvent(new Event('change'));"""
if old not in app:
    raise SystemExit("Provider selector source changed; refusing unsafe patch.")
app = app.replace(old, new, 1)
repls = [
("$('testConnection').onclick=async()=>{const status=$('connectionStatus');", "$('testConnection').onclick=async()=>{if(!requireFreeQuotaConfirmation())return;const status=$('connectionStatus');"),
("$('startBtn').onclick=async()=>{if(!picked.slides", "$('startBtn').onclick=async()=>{if(!requireFreeQuotaConfirmation())return;if(!picked.slides"),
("$('qualityAudit').onclick=async()=>{const btn=$('qualityAudit'),box=$('qualityAuditResult');", "$('qualityAudit').onclick=async()=>{if(!requireFreeQuotaConfirmation())return;const btn=$('qualityAudit'),box=$('qualityAuditResult');"),
("Gemini CLI: ${d.accounts.gemini.installed?'نصب است':'نصب نیست'} | Qwen Code: ${d.accounts.qwen.installed?'نصب است':'نصب نیست'}. برای تأیید ورود، آزمایش اتصال را اجرا کن.", "Gemini CLI: ${d.accounts.gemini.installed?'نصب است':'نصب نیست'}. برای تأیید ورود Google، آزمایش اتصال را اجرا کن."),
]
for before, after in repls:
    if before not in app:
        raise SystemExit("Expected app.js hook not found: " + before[:90])
    app = app.replace(before, after, 1)

old_html = '<option value="qwen-account">Qwen با ورود حساب (Plus/Pro)</option><option value="qwen">Qwen API Key</option>'
new_html = '<option value="qwen">QwenCloud رایگان با API Key</option>'
if old_html not in html:
    raise SystemExit("Qwen provider option not found; refusing unsafe patch.")
html = html.replace(old_html, new_html, 1)
old_hint = '<p class="hint" id="accountHint">Gemini: ورود حساب Google فردی. Qwen: نیازمند اشتراک فعال Plus یا Pro.</p>'
new_hint = '<p class="hint" id="accountHint">Gemini CLI با حساب Google شخصی؛ QwenCloud با API Key و سهمیه رایگان Singapore.</p>'
if old_hint not in html:
    raise SystemExit("Provider hint not found; refusing unsafe patch.")
html = html.replace(old_hint, new_hint, 1)
html = html.replace('<label class="field-label" for="baseUrl">نشانی API (اختیاری)</label><input id="baseUrl" type="url" placeholder="برای Qwen: آدرس پیش‌فرض استفاده می‌شود">', '<label class="field-label" for="baseUrl">نشانی API</label><input id="baseUrl" type="url" placeholder="نشانی API سازگار با OpenAI">', 1)
needle = '<p class="hint">کلید فقط برای همان درخواست از طریق پل محلی استفاده می‌شود و در فایل پروژه ذخیره نمی‌شود.</p>'
safety = needle + '<div id="qwenSafety" class="hint" hidden style="margin:10px 0;padding:12px;border:1px solid #e3b45b;border-radius:12px;background:#fff9eb"><strong>محافظ هزینه QwenCloud</strong><p>در پنل QwenCloud منطقه Singapore و دامنه International را انتخاب کن. از مسیر Benefits ← Model Invocation Quota برای مدل qwen4-max گزینه Free quota only را روشن کن. این گزینه باید قبل از اولین درخواست فعال باشد؛ در غیر این صورت پس از اتمام سهمیه، مصرف می‌تواند پولی شود.</p><label style="display:flex;gap:8px;align-items:flex-start"><input id="qwenFreeOnly" type="checkbox"><span>Free quota only را در پنل QwenCloud فعال کرده‌ام؛ اگر سهمیه تمام شود، درخواست‌ها باید متوقف شوند.</span></label><small>این تأیید داخل برنامه جایگزین تنظیم واقعی پنل نیست. کلید API در پروژه ذخیره نمی‌شود. پردازش QwenCloud از منطقه Singapore انجام می‌شود.</small></div>'
if needle not in html:
    raise SystemExit("API key privacy hint not found; refusing unsafe patch.")
html = html.replace(needle, safety, 1)
app_path.write_text(app, encoding="utf-8")
html_path.write_text(html, encoding="utf-8")
print("QwenCloud + Gemini provider UI patch applied.")
