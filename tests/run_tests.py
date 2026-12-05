"""Run the acceptance suite and save portable JSON/text evidence."""
from pathlib import Path
import io, json, sys, time, unittest
ROOT=Path(__file__).resolve().parents[1]

class RecordingResult(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self.records=[]
    def addSuccess(self,test):
        super().addSuccess(test);self.records.append({'test':test.id(),'status':'PASS'})
    def addFailure(self,test,err):
        super().addFailure(test,err);self.records.append({'test':test.id(),'status':'FAIL'})
    def addError(self,test,err):
        super().addError(test,err);self.records.append({'test':test.id(),'status':'ERROR'})

if __name__=='__main__':
    log=io.StringIO();start=time.perf_counter()
    suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'),pattern='test_*.py')
    result=unittest.TextTestRunner(stream=log,verbosity=2,resultclass=RecordingResult).run(suite)
    report={'status':'PASS' if result.wasSuccessful() else 'FAIL','tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'elapsed_seconds':round(time.perf_counter()-start,4),'cases':result.records,'scope':'Python pipeline, supplied/cleaned dataset, SQLite output, chart assets. Does not certify Power BI Desktop or Excel native rendering.'}
    (ROOT/'tests/test_results.json').write_text(json.dumps(report,indent=2)+'\n')
    (ROOT/'tests/test_results.txt').write_text(log.getvalue())
    print(log.getvalue());sys.exit(0 if result.wasSuccessful() else 1)
