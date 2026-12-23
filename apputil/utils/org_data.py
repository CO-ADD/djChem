import os
from pathlib import Path
import math
import numpy as np
from django_rdkit.models import *
from django_rdkit.config import config
from django.conf import settings

from apputil.utils.data import join_lst, limit_lst, to_num, strList_to_List, split_StrList

import logging
logger = logging.getLogger(__name__)

#-----------------------------------------------------------------------------
def get_Organism():
#-----------------------------------------------------------------------------
    pass