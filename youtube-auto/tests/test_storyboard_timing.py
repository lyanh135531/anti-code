import unittest

from modules.subtitle_parser import PhraseTiming, WordTiming, align_scene_timing


class StoryboardTimingTests(unittest.TestCase):
    def test_scene_cut_uses_spoken_onset_and_keeps_the_pause(self):
        words = [WordTiming("He", .1, .3), WordTiming("waited.", .3, .7),
                 WordTiming("Then", 2.1, 2.4), WordTiming("ran.", 2.4, 3)]
        starts, captions = align_scene_timing(
            ["He waited.", "Then ran."], [PhraseTiming(words, .1, 3)])
        self.assertEqual(starts, [0, 2.1])
        self.assertEqual([(c.start, c.end) for c in captions], [(.1, .7), (2.1, 3)])

    def test_wrong_narration_cannot_be_used_for_cuts(self):
        word = WordTiming("Stayed.", .2, .7)
        with self.assertRaisesRegex(ValueError, "does not match"):
            align_scene_timing(["Ran."], [PhraseTiming([word], .2, .7)])
