import os

from Process_Jobs import process_jobs
from Utilities_and_Cosmetics import read_json, validate_job, process_tech_drawing_json, drilling_types, non_drilling_types


"""
This notebook's purpose is processing the JSON files of parts in order to assign jobs to the holes they are being
performed on, in the relevant topology (I'm using the mask).a


The data is being processed as follows:  
1 - Iterating on the each part's jobs.

2 - Creating a dictionary that holds all the topologies of that part (a separate dictionary for each part).

3 - Assigning holes groups to their topology.  

4 - Assigning jobs by the order they have been performed, for each hole.
"""

# Path to JSON's folder
jsons_dir_path = "C:\\SolidCAM\\Code Project - PyCharm\\JSONs"


# Path to Tech_Drawing_JSONs
tech_drawing_jsons_dir_path = "C:\\SolidCAM\\Code Project - PyCharm\\Tech_Drawing_JSONs"


# Holds, for each part, its own topologies dictionary - key is the part name, value is the part's topologies_dict
parts_dict = {}

def processing_loop():
    # Going over on all the parts, and process them
    for part_name in os.listdir(jsons_dir_path):
        # Processing only files that ends with .json
        if part_name.endswith('.json'):
            file_path = os.path.join(jsons_dir_path, part_name)

            # Read the JSON file
            data = read_json(file_path)

            # Holds all the different topologies masks of THIS part only - a new, empty dictionary for each part,
            # so hole groups, holes and drawing information of different parts are never mixed together
            topologies_dict = {}

            # Going over all jobs in the part
            print(f"Part name is: {part_name}")
            for job in data["event_data"]["jobs"]:
                # Processing only specific jobs of interest
                if job["type"] not in drilling_types and job["type"] not in non_drilling_types:
                    continue

                # Making sure all the relevant fields in the JSON exist and are correct
                validate_job(job, part_name)

                # Checking if the job is not pre-drilling for creating pockets
                if job["geometry"].get("recognized_holes_groups") is not None:
                    # Processing the job
                    process_jobs(job, part_name, topologies_dict)

            # Processing the tech drawing JSON we get from AI tools (Gemini), and adding its info
            drawing_part_name = "DRAWING_" + part_name
            process_tech_drawing_json(tech_drawing_jsons_dir_path, drawing_part_name, topologies_dict)

            # Saving this part's topologies
            parts_dict[part_name] = topologies_dict

            print(f"\n***********************\n")

processing_loop()


print("\n\nRUNINININIG\n\n")


# ### Printing Stats
# """
# Most of the stats that are printed here are used for DEBUGGING purposes.
# In order to change the stats that are being printed, go to the method 'print' under
# 'HoleGroup' class.
# """

# bold_s = '\033[1m' # Start to write in bold
# bold_e = '\033[0m' # End to write in bold

# # Printing the updated dictionaries (part by part), and saving the output
# for part_name, topologies_dict in parts_dict.items():
#   print("======================================================")
#   print(f"{bold_s}Part: {part_name}{bold_e}")
#   print("======================================================\n")

#   for topology in topologies_dict.values():
#     print(f"{bold_s}Topology: {topology.topology} | Mask: {topology.topology_mask}{bold_e}")
#     print(f"Total number of holes groups under this topology: {len(topology.holes_groups)}")
#     total_instances = 0
#     for hole_group in topology.holes_groups:
#       total_instances += len(hole_group.centers)
#     print(f"Total number of holes in all holes groups in this topology: {total_instances}\n")


#     for group_index, group in enumerate(topology.holes_groups):
#       group.print(group_index+1)
#     print("\n______________________________________________________")
#     print("******************** NEW TOPOLOGY ********************")
#     print("______________________________________________________\n")


