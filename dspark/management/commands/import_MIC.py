import os, sys
import pandas as pd
import logging
from tqdm import tqdm
from decimal import Decimal

from djCHEM import settings
from django.core.management.base import BaseCommand, CommandError

from dspark.models import Spark_Organism
from apputil.models import Taxonomy
from rdkit import Chem
from rdkit.Chem import PandasTools

logger = logging.getLogger(__name__)

#================================================================================================
class Command(BaseCommand):
#================================================================================================
    
    command_process = "SPARK MC"

    #------------------------------------------------------------------  
    def add_arguments(self, parser):
    #------------------------------------------------------------------  
        # parser.add_argument("--projectid")
        # parser.add_argument("--xlsx_file")
        parser.add_argument("--csv",action="store",default=None,help='CSV')
        
        parser.add_argument("--upload",action="store_true",default=False)
        parser.add_argument("--overwrite",action="store_true",default=False)


    #------------------------------------------------------------------  
    def _process_csv(self, CsvFile, *args, **kwargs):
    #------------------------------------------------------------------  
        
        upload = kwargs.get('upload', False)
        overwrite = kwargs.get('overwrite', False)
        
        verbose = kwargs.get('verbose', 0)
        print(f" [{self.command_process}] Reading {CsvFile}")
        
        data = []
        
        df = pd.read_csv(CsvFile)
        nTotal = len(df)

        for idx,row in tqdm(df.iterrows(),total=nTotal):
            djOrg = Spark_Organism.find(row['Species'],row['Strain'])
            if djOrg is None:
                djOrg = Spark_Organism()
                
                djTax = Taxonomy.get(row['Species'])
                if djTax is None:
                    djTax = Taxonomy()
                    djTax.organism_name = row['Species']
                
                    if upload:
                        djTax.save()
                #- Strains ---------------------------------------
                _strains = [row['Strain']]
                if not pd.isna(row["Strain - Other IDs"]):
                    for _s in str(row["Strain - Other IDs"]).split(";"):
                        _strains.append(_s.strip())
                        
                djOrg.organism_name = djTax        
                djOrg.strain_ids = _strains
                djOrg.genotype = row["Strain Genotype"]
                djOrg.phenotype = row["Phenotype"]
                djOrg.accu_phenotype = row["Accumulation phenotype"]
                djOrg.strain_notes = row["Strain notes"]
                if 'Clinical isolate?' in row:
                    if row['Clinical isolate?'] == 'Yes':
                        djOrg.strain_type = ["Isolate"]

                if upload:
                    djOrg.save()
                
                print(f" [Org] {row['Species']} {_strains}")    
        

    #------------------------------------------------------------------  
    def handle(self, *args, **options):
    #------------------------------------------------------------------  
        
        if options['csv']:
            if os.path.isfile(options['csv']):
                self._process_csv(options['csv'],upload=options['upload'])                
        return()
        
