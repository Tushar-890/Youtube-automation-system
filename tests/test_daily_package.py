import unittest
from automation.generate_daily_package import validate

def story(kind, title, count):
    dialogue = ("चलो मिलकर गाएँ और खेलें, आज नया कमाल करेंगे। " * (9 if kind == "full" else 5)).strip()
    lyric = ("ताली बजाओ, मुस्कुराओ, मिलकर नया रंग सजाओ। " * (8 if kind == "full" else 4)).strip()
    return {"format":kind,"title":title,"song":{"title":"मस्ती का गीत","lyrics":lyric,"musical_style":"बच्चों का चंचल ताल वाला गीत"},
      "scenes":[{"location":"बगीचा","visual_description":"दोस्त दौड़ते हैं और गेंद पकड़ते हैं।",
        "dialogue":[{"speaker":"Golu","text":dialogue}]} for _ in range(count)]}

class DailyPackageTests(unittest.TestCase):
    def package(self):
        return {"date":"2027-01-01",
          "characters":[{"name":"Golu"},{"name":"Mili"},{"name":"Chiku"}],
          "videos":[story("full","कहानी एक",5),story("short","कहानी दो",3),
                    story("full","कहानी तीन",5),story("short","कहानी चार",3)]}
    def test_valid_four_video_package(self):
        self.assertEqual(len(validate(self.package(),{})["videos"]),4)
    def test_rejects_previous_day_character_reuse(self):
        with self.assertRaisesRegex(ValueError,"reuses previous-day"):
            validate(self.package(),{"previous_character_names":["Golu"]})
    def test_rejects_duplicate_titles(self):
        p=self.package(); p["videos"][1]["title"]=p["videos"][0]["title"]
        with self.assertRaisesRegex(ValueError,"unique"):
            validate(p,{})
    def test_rejects_wrong_scene_count(self):
        p=self.package(); p["videos"][0]["scenes"]=p["videos"][0]["scenes"][:3]
        with self.assertRaises(ValueError):
            validate(p,{})

if __name__=="__main__": unittest.main()
