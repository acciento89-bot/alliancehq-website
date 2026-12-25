import pathlib, unittest, re
root=pathlib.Path(__file__).resolve().parents[1]
class Design(unittest.TestCase):
 def test_command_center_theme_on_every_page(self):
  for file in root.glob('*.html'):
   with self.subTest(page=file.name):
    self.assertIn('assets/command-center.css',file.read_text())
  self.assertTrue((root/"assets/command-center.css").exists(),"missing shared theme")

  css=(root/'assets/command-center.css').read_text()
  self.assertIn('#f3bd2f',css.lower()); self.assertIn('#141413',css.lower())
  self.assertIn('@media',css); self.assertIn(':focus-visible',css)
 def test_homepages_have_demo_and_existing_navigation(self):
  for name in ('index.html','en.html'):
   html=(root/name).read_text()
   self.assertIn('hero-command-preview',html)
   self.assertRegex(html,r'Beispielansicht|Example view')
   for section in ('features','dashboard','pricing','faq'):
    self.assertIn(f'id="{section}"',html)
   for link in ('install','dashboard','store','support'):
    self.assertIn(f'data-link="{link}"',html)
   self.assertIn('assets/logo-128.png',html); self.assertIn('contact.html',html)
 def test_phone_only_legal_and_no_dead_anchor(self):
  for page in ('contact.html','404.html','index.html','en.html'):
   html=(root/page).read_text(); self.assertNotIn('tel:',html); self.assertNotIn('#how',html)
if __name__=='__main__': unittest.main()
