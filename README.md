# SPARK-Migration
This script was developed to help with a platform migration done by Lovejoy Library at Southern Illinois University Edwardsville in 2024/2025. The script is designed to assist with metadata configuration to take metadata created in and pulled out of Bepress and ready it for ingest into Preservica. 

The script pulls desired metadata from sidecar metadata files and transforms it into a csv file. It crosswalks this metadata from a custom schema into Dublin Core. 

From the code end, it's pretty simple: crawl through the file, pull and massage the data, push it to a csv in each file.

Project specifications were developed by Marcella Lees, and the script was written by Max Bremer. Testing and refinement was done jointly.

Project Scope and Needs document: https://drive.google.com/file/d/1tUhKlHbavRn-vDm4Efa90eZhA9RoAhkU/view?usp=sharing
