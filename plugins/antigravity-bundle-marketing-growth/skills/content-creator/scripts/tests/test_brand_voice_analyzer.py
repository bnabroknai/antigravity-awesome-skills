import unittest
import sys
import os
import json

# Add the parent directory to sys.path to import the script
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from brand_voice_analyzer import BrandVoiceAnalyzer, analyze_content

class TestBrandVoiceAnalyzer(unittest.TestCase):
    def setUp(self):
        self.analyzer = BrandVoiceAnalyzer()

    def test_analyze_text_basic(self):
        text = "This is a formal and professional text. Therefore, we should optimize our strategy."
        results = self.analyzer.analyze_text(text)

        self.assertIn('word_count', results)
        self.assertEqual(results['word_count'], 13)
        self.assertIn('readability_score', results)
        self.assertIn('voice_profile', results)
        self.assertIn('sentence_analysis', results)
        self.assertIn('recommendations', results)

        # Check voice profile
        self.assertEqual(results['voice_profile']['formality']['dominant'], 'formal')
        self.assertEqual(results['voice_profile']['tone']['dominant'], 'professional')

    def test_analyze_text_casual_friendly(self):
        text = "Hey! This is awesome. I love it! Let's enjoy this together."
        results = self.analyzer.analyze_text(text)

        self.assertEqual(results['voice_profile']['formality']['dominant'], 'casual')
        self.assertEqual(results['voice_profile']['tone']['dominant'], 'friendly')

    def test_calculate_readability(self):
        # Complex text should have lower score
        complex_text = "The implementation of the strategic initiative requires comprehensive optimization of all leverage points."
        # Simple text should have higher score
        simple_text = "The cat sat on the mat."

        complex_score = self.analyzer._calculate_readability(complex_text)
        simple_score = self.analyzer._calculate_readability(simple_text)

        self.assertTrue(simple_score > complex_score)
        self.assertTrue(0 <= complex_score <= 100)
        self.assertTrue(0 <= simple_score <= 100)

    def test_count_syllables(self):
        self.assertEqual(self.analyzer._count_syllables("cat"), 1)
        self.assertEqual(self.analyzer._count_syllables("beautiful"), 3)
        # Test silent e adjustment in the implementation
        # "make" -> m (0), a (1), k (1), e (2) -> ends with e -> 1
        self.assertEqual(self.analyzer._count_syllables("make"), 1)
        # "extreme" -> e (1), x (1), t (1), r (1), e (2), m (2), e (3) -> ends with e -> 2
        self.assertEqual(self.analyzer._count_syllables("extreme"), 2)

    def test_analyze_sentences(self):
        text = "Sentence one. Sentence two? Sentence three! And four."
        analysis = self.analyzer._analyze_sentences(text)
        self.assertEqual(analysis['count'], 4)
        self.assertEqual(analysis['average_length'], 2.0)

    def test_generate_recommendations(self):
        # Test low variety
        analysis = {
            'readability_score': 50,
            'sentence_analysis': {'variety': 'low'},
            'voice_profile': {'formality': {'dominant': 'formal'}}
        }
        recs = self.analyzer._generate_recommendations(analysis)
        self.assertTrue(any("Vary sentence length" in r for r in recs))

        # Test low readability
        analysis['readability_score'] = 10
        recs = self.analyzer._generate_recommendations(analysis)
        self.assertTrue(any("simplifying language" in r for r in recs))

    def test_analyze_content_json(self):
        text = "Professional content."
        result = analyze_content(text, output_format='json')
        data = json.loads(result)
        self.assertEqual(data['word_count'], 2)

    def test_analyze_content_text(self):
        text = "Professional content."
        result = analyze_content(text, output_format='text')
        self.assertIn("Brand Voice Analysis", result)
        self.assertIn("Word Count: 2", result)

    def test_empty_input(self):
        results = self.analyzer.analyze_text("")
        self.assertEqual(results['word_count'], 0)
        self.assertEqual(results['readability_score'], 0)
        self.assertEqual(results['sentence_analysis']['count'], 0)

if __name__ == '__main__':
    unittest.main()
