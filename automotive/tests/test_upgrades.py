import io
import unittest
import zipfile
import numpy as np
from PIL import Image,ImageDraw
from app import MODULES
from batch import bundle
from projects import factoryvision,parkvision,roadsense,batteryiq,fleetmind,autopredict,autodoc


class Upgrades(unittest.TestCase):
    def test_missing_and_shift(self):
        result=factoryvision.run('',18,factoryvision.demo())
        self.assertEqual(result['table'][1][2],'Missing')
        self.assertEqual(result['table'][5][2],'Shift 17.0 px')

    def test_uniform_light(self):
        ref=factoryvision.demo()[0]
        brighter=Image.fromarray(np.asarray(ref)+25)
        self.assertEqual(factoryvision.run('',18,[ref,brighter])['metrics']['Review'],0)

    def test_parking_shadow(self):
        ref=parkvision.demo()[0]
        current=ref.copy()
        ImageDraw.Draw(current).rectangle((20,20,70,100),fill=4)
        result=parkvision.run('',20,[ref,current])
        self.assertEqual(result['metrics']['Uncertain'],1)
        self.assertEqual(result['metrics']['Free'],7)

    def test_empty_parking(self):
        ref=parkvision.demo()[0]
        self.assertEqual(parkvision.run('',20,[ref,ref])['metrics']['Free'],8)

    def test_road_shapes(self):
        result=roadsense.run('',26,roadsense.demo())
        self.assertEqual({r[0] for r in result['table']},{'Elongated','Broad'})

    def test_no_road_marks(self):
        result=roadsense.run('',26,[Image.new('L',(640,400),120)])
        self.assertEqual(result['metrics']['Candidates'],0)

    def test_gap(self):
        data="seconds,current_a,voltage_v\n0,1,1\n1,1,1\n2,1,1\n10,1,1"
        self.assertEqual(batteryiq.run(data,10)['metrics']['Wide gaps'],1)

    def test_variable_energy(self):
        data="seconds,current_a,voltage_v\n0,1,100\n3600,3,200"
        self.assertEqual(batteryiq.run(data,10)['metrics']['Energy kWh'],.35)

    def test_fleet_gap(self):
        result=fleetmind.run(fleetmind.sample,6)
        self.assertEqual(result['metrics']['Excess gal'],5.33)
        self.assertEqual(result['table'][0][0],'T02')

    def test_last_position(self):
        result=fleetmind.run(fleetmind.sample,6)
        t=next(r for r in result['table'] if r[0]=='T01')
        self.assertEqual(t[5:7],[41.66,-91.53])

    def test_forward_fit(self):
        a=autopredict.run(autopredict.sample,3)
        b=autopredict.run(autopredict.sample.replace('300,2.6','300,7.1'),3)
        self.assertEqual(a['table'][-1][-1],b['table'][-1][-1])
        self.assertEqual(a['metrics']['Trend MAE'],.115)

    def test_flat(self):
        data="hours,vibration_mm_s\n0,1\n1,1\n2,1\n3,1"
        self.assertEqual(autopredict.run(data,2)['metrics']['Time to limit'],'No rising trend')

    def test_chinese(self):
        result=autodoc.run(autodoc.sample,'屏幕亮度')
        self.assertEqual(result['table'][0][0],11)
        self.assertIn('brightness',result['table'][0][2])

    def test_manual_line_numbers(self):
        result=autodoc.run('Manual\n\n\nDaylight lamps','lamps')
        self.assertEqual(result['table'][0][0],4)

    def test_archive(self):
        with zipfile.ZipFile(io.BytesIO(bundle(MODULES))) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()),16)
            self.assertEqual(z.read('Results.html').count(b'<section>'),10)
            for name in MODULES:
                self.assertIn(name+'.csv',z.namelist())
