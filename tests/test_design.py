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
 def test_phone_only_relevant_pages_and_no_dead_anchor(self):
  for page in ('404.html','index.html','en.html'):
   html=(root/page).read_text(); self.assertNotIn('tel:',html); self.assertNotIn('#how',html)
 def test_approved_public_business_line_in_imprint_and_contact(self):
  imprint=(root/'imprint.html').read_text()
  self.assertIn('href="tel:+4921197533316">+49 211 97533316</a>',imprint)
  self.assertIn('mailto:contact@kamilunavo.com',imprint)
  self.assertEqual(re.findall(r'tel:([^"\s<]+)', imprint), ['+4921197533316'])
  for page in root.glob('*.html'):
   if page.name not in ('imprint.html','contact.html'):
    self.assertNotIn('tel:+4921197533316',page.read_text(),page.name)
 def test_privacy_reflects_verified_same_host_german_infrastructure(self):
  privacy=(root/'privacy.html').read_text()
  self.assertNotIn('Railway',privacy)
  self.assertIn('demselben Hetzner-Server in Deutschland',privacy)
  self.assertIn('same Hetzner server in Germany',privacy)
  self.assertIn('PostgreSQL-Datenbankdienst',privacy)
  self.assertIn('PostgreSQL database service is also deployed',privacy)
  for claim in ('90 Tage','180 Tage','30 Tagen','90 days','180 days','30-day','encrypted backups','encrypted connection'):
   self.assertNotIn(claim,privacy)
 def test_discord_subscription_information_and_business_contact(self):
  privacy=(root/'privacy.html').read_text(); terms=(root/'terms.html').read_text()
  self.assertNotIn('acciento89@gmail.com',privacy)
  self.assertIn('mailto:contact@kamilunavo.com',privacy)
  self.assertEqual(terms.count('26729692307351-How-to-Cancel-your-Premium-App-Subscription'),2)
  self.assertEqual(terms.count('360012668071-Refund-Policy'),2)
  self.assertEqual(terms.count('mailto:contact@kamilunavo.com'),2)
  for page in ('index.html','en.html'):
   self.assertIn('26729692307351-How-to-Cancel-your-Premium-App-Subscription',(root/page).read_text())
if __name__=='__main__': unittest.main()
