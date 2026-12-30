import unittest
from collect import extract, merge, safe, BLOCK, LINKS, SOURCES

class BoardTests(unittest.TestCase):
    def test_sources(self):
        for name,tail in [('ACJS','/jobs/view/assistant-professor/68243817/'),
                          ('HigherEdJobs','/faculty/details.cfm?JobCode=12345'),
                          ('ASC','/wp-content/uploads/position_ad_test.pdf'),
                          ('Wichita State','/jobs/assistant-professor'),
                          ('Northern Illinois','/postings/97684'),
                          ('UC Irvine','/JPF12345')]:
            root=SOURCES[name][0].split('/')[2]
            link='https://'+root+tail
            row=(link,'Criminal Justice','Faculty')
            jobs,_,_=extract(name,[row,row])
            self.assertEqual(list(jobs),[link])

    def test_boundaries(self):
        for link in ('https://other.org/','http://careers.acjs.org/jobs/','https://careers.acjs.org@other.org/'):
            self.assertFalse(safe(link,SOURCES['ACJS'][0]))
        self.assertTrue(BLOCK.search('Just a moment...'))
        jobs,nxt,links=extract('ACJS',[('https://careers.acjs.org/jobs/?page=2','Next','')])
        self.assertTrue(nxt and not jobs and not links)

    def test_preserve(self):
        job={'url':'u','source':'ACJS','title':'Test'}
        archive={'jobs':[{'url':'v'}]}
        result=merge({},archive,{'u':job,'v':{'url':'v'}},'2026-12-29')
        self.assertEqual(len(result),1)
        reviewed={'jobs':[{'url':'primary','crossPosts':['u']}]}
        self.assertEqual(merge({'candidates':result},reviewed,{'u':job},'2026-12-30'),[])
        self.assertEqual(result,merge({'candidates':result},archive,{},'2026-12-30'))
        updated=merge({'candidates':result},archive,{'u':job},'2026-12-30')[0]
        self.assertEqual((updated['first'],updated['last']),('2026-12-29','2026-12-30'))

    def test_rendered_link(self):
        import shutil
        if not shutil.which('google-chrome'):
            self.skipTest('Chrome not available locally')
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=shutil.which('google-chrome'))
            page=b.new_page()
            page.set_content("""<h2>Test College</h2><p>Position: Assistant Professor<br>
                <a href="https://asc41.org/wp-content/uploads/ad.pdf">Position Details</a></p>""")
            jobs,_,_=extract('ASC',page.evaluate(LINKS))
            self.assertIn('Test College',next(iter(jobs.values()))['title'])
            b.close()
