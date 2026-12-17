import subprocess, time
from playwright.sync_api import sync_playwright
server=subprocess.Popen(['python','-m','http.server','8765','--bind','127.0.0.1','--directory','preview'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 time.sleep(.5)
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
  ctx=browser.new_context(viewport={'width':390,'height':844})
  page=ctx.new_page(); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto('http://127.0.0.1:8765'); page.locator('.card').first.wait_for()
  assert page.locator('.card').count()==2
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  page.locator('#priceFilter').select_option('10000'); assert page.locator('.card').count()==1
  page.locator('#priceFilter').select_option(''); page.locator('#search').fill('SUV');assert page.locator('.card').count()==1
  page.get_by_role('button',name='View details').click();assert page.locator('dialog').is_visible();page.locator('#closeDetails').click()
  page.goto('http://127.0.0.1:8765/#admin');page.locator('#demoLogin').click()
  for k,v in {'year':'2022','make':'QA-Test','model':'Hatchback','price':'11900','mileage':'80000','description':'Test listing'}.items():page.locator('#'+k).fill(v)
  page.locator('#status').select_option('draft');page.locator('#save').click();page.get_by_text('Vehicle saved.').wait_for()
  row=page.locator('.admin-row').filter(has_text='QA-Test');assert row.count()==1
  page.goto('http://127.0.0.1:8765/#inventory');page.locator('#search').fill('QA-Test');assert page.locator('.card').count()==0
  page.goto('http://127.0.0.1:8765/#admin');row.get_by_role('button',name='Edit').click();page.locator('#status').select_option('available');page.locator('#price').fill('11000');page.locator('#save').click()
  page.get_by_text('Vehicle saved.').wait_for()
  page.goto('http://127.0.0.1:8765/#inventory');page.locator('#search').fill('QA-Test');assert page.locator('.card').count()==1;assert '$11,000' in page.locator('.card').inner_text()
  page.goto('http://127.0.0.1:8765/#admin');row.get_by_role('button',name='Mark sold').click();page.get_by_text('Status updated.').wait_for()
  page.goto('http://127.0.0.1:8765/#inventory');page.locator('#search').fill('QA-Test');assert page.locator('.card').count()==0
  page.reload();page.goto('http://127.0.0.1:8765/#admin');page.locator('#demoLogin').click();assert 'sold' in page.locator('.admin-row').filter(has_text='QA-Test').inner_text()
  page.locator('#logout').click();assert page.locator('#login').is_visible() and not page.locator('#manager').is_visible()
  assert not errors,errors
  print('PASS: mobile viewport, inventory rendering, price/search filtering, details, draft hidden, create/edit, publish, sold hidden, refresh persistence, sign-out, zero JS exceptions.')
  browser.close()
finally:
 server.terminate()
