import pathlib, unittest, re
ROOT=pathlib.Path(__file__).resolve().parents[1]
class BusinessPhone(unittest.TestCase):
 def test_public_phone_is_correct_and_only_relevant_pages(self):
  for page in ROOT.glob("*.html"):
   html=page.read_text()
   for candidate in re.findall(r'tel:([^"\s<]+)', html):
    self.assertEqual(candidate, "+4921197533316")
   for candidate in re.findall(r"\+49(?:[ .-]?\d){8,15}", html):
    self.assertEqual(re.sub(r"\D", "", candidate), "4921197533316")
   if page.name in ("contact.html","imprint.html"):
    self.assertIn('href="tel:+4921197533316">+49 211 97533316</a>',html)
    self.assertIn('mailto:contact@kamilunavo.com',html)
   else: self.assertNotIn('tel:+4921197533316',html)
 def test_bilingual_phone_notice_has_processor_and_alternative(self):
  privacy=(ROOT/"privacy.html").read_text()
  for lang in ("de","en"):
   section=re.search(r'<article[^>]*data-lang-section="'+lang+r'"[^>]*>(.*?)</article>',privacy,re.S).group(1)
   for fragment in ("sipgate GmbH","sona","https://sona.sipgate.de/unterauftragnehmer/","mailto:contact@kamilunavo.com"):
    self.assertIn(fragment,section)
   self.assertRegex(section,r"Transkription|transcript")
   self.assertRegex(section,r"Zusammenfassung|summary")
   self.assertNotRegex(section,r"nicht aufgezeichnet|not recorded|never stored|keine Speicherung")
  self.assertNotIn("Railway",privacy)
 def test_contact_discloses_ai_and_terms_keep_discord_rights(self):
  contact=(ROOT/"contact.html").read_text()
  self.assertIn("KI-Telefonassistent",contact); self.assertIn("AI telephone assistant",contact)
  self.assertIn("privacy.html",contact)
  terms=(ROOT/"terms.html").read_text()
  self.assertEqual(terms.count("26729692307351-How-to-Cancel-your-Premium-App-Subscription"),2)
  self.assertEqual(terms.count("360012668071-Refund-Policy"),2)
  self.assertIn("Widerrufsrechts",terms);self.assertIn("right of withdrawal",terms)
  self.assertEqual(terms.count("contact.html"),2)
if __name__=="__main__": unittest.main()
