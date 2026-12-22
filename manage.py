import os,sys
sys.path[:0]=[os.getcwd(),os.path.abspath('runtime/lib')]
os.environ['DJANGO_SETTINGS_MODULE']='settings'
from django.core.management import execute_from_command_line
execute_from_command_line(sys.argv)
