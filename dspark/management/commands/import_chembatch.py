import os, sys
import pandas as pd
import logging
from tqdm import tqdm
from decimal import Decimal

from djCHEM import settings
from django.core.management.base import BaseCommand, CommandError

from dspark.models import Spark_ChemStructure, Spark_ChemBatch
from rdkit import Chem
from rdkit.Chem import PandasTools

logger = logging.getLogger(__name__)

#================================================================================================
class Command(BaseCommand):
#================================================================================================
    
    command_process = "SPARK ChemBatches"

    #------------------------------------------------------------------  
    def add_arguments(self, parser):
    #------------------------------------------------------------------  
        # parser.add_argument("--projectid")
        # parser.add_argument("--xlsx_file")
        parser.add_argument("--sdf",action="store",default=None,help='SDFile')
        
        parser.add_argument("--upload",action="store_true",default=False)
        parser.add_argument("--overwrite",action="store_true",default=False)

    @staticmethod
    def _to_Decimal(djObj,djField,inDict,inKey):
        if inKey in inDict:
            if inDict[inKey]:
                setattr(djObj,djField,Decimal(str(inDict[inKey]).replace(',','')))
                
    @staticmethod
    def has_r_group(mol):
        if mol is None:
            return False
        # Atomic number 0 represents '*' (dummy atom / R-group)
        return any(atom.GetAtomicNum() == 0 for atom in mol.GetAtoms())

    #------------------------------------------------------------------  
    def _process_sdf(self, SDFile, *args, **kwargs):
    #------------------------------------------------------------------  
        
        upload = kwargs.get('upload', False)
        overwrite = kwargs.get('overwrite', False)
        
        verbose = kwargs.get('verbose', 0)
        print(f" [{self.command_process}] Reading {SDFile}")
        
        data = []
        
        supplier = Chem.SDMolSupplier(SDFile, removeHs=False)
        for mol in tqdm(supplier):
            use_mol = True
            use_smiles = False
            
            if mol is not None:
                row = mol.GetPropsAsDict()
            
            if self.has_r_group(mol):                    # R Structures
                mol_smiles = Chem.MolToSmiles(mol)
                use_mol =False
                use_smiles =True
            elif mol is None or mol.GetNumAtoms() == 0:   # Skip malformed records try SMILES
                use_mol =False
                if 'SMILES' in row:
                    if row['SMILES'] != '':
                        mol_smiles = row['SMILES'] 
                        mol = Chem.MolFromSmiles(mol_smiles)        
                        if mol is None or mol.GetNumAtoms() == 0 or self.has_r_group(mol):
                            use_smiles =True
                            
                #print(f" {use_mol} {mol_smiles} {Chem.MolToSmiles(mol)} ")    
            # Extract all SDF properties as a dictionary
            
            
            # Add the molecule object and title/name
            # row["SMol"] = mol
            # row["Name"] = row["Compound Name"]
            
            _sid = row["Compound Name"]
            _bid = row["Batch Compound-Batch ID"]
            
            if upload:
                djChem = Spark_ChemStructure.get(_sid)
                if djChem is None:
                    #print(Chem.MolToSmiles(mol))
                    djChem = Spark_ChemStructure()
                    djChem.structure_id = _sid
                    print(f" Mol {use_mol} - SMI {use_smiles} [{Chem.MolToSmiles(mol)} - {mol_smiles}")
                    if use_mol: 
                        djChem.smol = mol
                        djChem.smiles = Chem.MolToSmiles(mol)
                    elif use_smiles:
                        djChem.smol = None
                        djChem.smiles = mol_smiles
                    else:
                        djChem.smol = None
                        djChem.smiles = ''
                                                     
                    self._to_Decimal(djChem,'logd',row, "log D")
                    self._to_Decimal(djChem,'logs',row, "log S")
                    self._to_Decimal(djChem,'pka',row,"pKa")
                    self._to_Decimal(djChem,'cns_mpo_score',row,"CNS MPO score")
                    if "pKa type" in row:
                        djChem.pka_notes = f'{row["pKa type"]}; Acidic: {row["pKa (Acidic)"]}; Basic: {row["pKa (Basic)"]}'

                    djChem.save(use_mol=use_mol)
                                        
                djBatch = Spark_ChemBatch.get(_bid)
                if djBatch is None:
                    djBatch = Spark_ChemBatch()
                    djBatch.batch_id = _bid
                    djBatch.structure_id = djChem
                    djBatch.batch_salt = row["Batch Salt"]
                    self._to_Decimal(djBatch,'full_mw',row,"Batch Formula weight")
                    
                    _arr = []
                    for _f in ["Alternate Names","External ID"]:
                        if _f in row and row[_f]:
                            _arr.append(str(row[_f]))
                    if len(_arr)>0:
                        djBatch.batch_names = "; ".join(_arr)
                    else:
                        djBatch.batch_names = ""
                    
                    _arr = []
                    for _f in ["Alternate Source ID","PubMed ID","DOI"]:
                        if _f in row and row[_f]:
                            _arr.append(str(row[_f]))
                    if len(_arr)>0:
                        djBatch.source = "; ".join(_arr)
                    else:
                        djBatch.source = ""

                    djBatch.save()

            data.append(row)
        print(f" [{self.command_process} {len(data)} Entries")

        
        #df = PandasTools.LoadSDF(SDFile,molColName="SMol",idName="Compound Name",includeFingerprints=False)
        #print(df.columns())
            
                
    #------------------------------------------------------------------  
    def handle(self, *args, **options):
    #------------------------------------------------------------------  
        
        if options['sdf']:
            if os.path.isfile(options['sdf']):
                self._process_sdf(options['sdf'],upload=options['upload'])                
        return()
        
        

