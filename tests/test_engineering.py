import unittest
from core.engineering import phaselab, heatlab, corrosion_weight_loss, corrosion_current, galvanic_check, ecolab, autopsy

class TestMatVerse(unittest.TestCase):
    def test_phase_hypoeutectoid_fractions_sum(self):
        r=phaselab(.45,25)
        self.assertAlmostEqual(sum(r['fractions'].values()),100,places=6)
    def test_phase_rejects_invalid_carbon(self):
        with self.assertRaises(ValueError): phaselab(3,25)
    def test_phase_above_eutectoid_no_fraction_claim(self):
        r=phaselab(.45,800)
        self.assertIn('Not calculated',r['fractions'])
    def test_heat_ms(self):
        r=heatlab(.45,'Quenching','Water')
        self.assertAlmostEqual(r['ms_c'],348.65,places=2)
    def test_heat_invalid(self):
        with self.assertRaises(ValueError): heatlab(.45,'Tempering','Water')
    def test_corrosion_weight_loss(self):
        self.assertAlmostEqual(corrosion_weight_loss(50,10,240,7.85),0.23248408,places=6)
    def test_corrosion_zero_area(self):
        with self.assertRaises(ValueError): corrosion_weight_loss(5,0,10,7.8)
    def test_corrosion_current_positive(self):
        self.assertGreater(corrosion_current(10,27.9,7.85),0)
    def test_galvanic_anode(self):
        r=galvanic_check('Zinc','Copper',2,10)
        self.assertEqual(r['anode'],'Zinc')
        self.assertIn('Small-anode',r['warning'])
    def test_ecolab_balance(self):
        r=ecolab(100,80,90)
        self.assertAlmostEqual(r['contained_kg'],80)
        self.assertAlmostEqual(r['recovered_kg']+r['loss_kg'],80)
    def test_ecolab_invalid_efficiency(self):
        with self.assertRaises(ValueError): ecolab(100,80,110)
    def test_autopsy_empty(self):
        self.assertEqual(autopsy([]),[])
    def test_autopsy_explanation(self):
        self.assertTrue(autopsy(['Cracking'])[0]['why'])

if __name__=='__main__': unittest.main()


def test_phasediagram_and_prep():
    from core.phasediagram import analyze
    from core.prep import advise
    r = analyze(0.45, 25)
    assert 55 < r["micro"]["Pearlite"] < 60
    assert analyze(0.4, 1000)["key"] == "γ"
    assert analyze(0.4, 800)["key"] == "α+γ"
    assert advise(120)["next_grit"] == 240
