def get_valid_input(valid_input, prompt):
    while True:
        given_input = input(prompt).upper()
        if given_input in valid_input:
            return given_input
        print("Invalid input!")
        