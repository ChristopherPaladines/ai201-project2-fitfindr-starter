def isPalindrome(self, s: str) -> bool:
    """
    input: s - string "hi im a palindrome 67!"
    output: bool true and false
    accepts: letters,numbers,spaces
    """
    s = s.lower()
    og_palindrome_dict = {}
    valid_palindrome = {}

    for char in s:
        if char in og_palindrome_dict:
            og_palindrome_dict[char] += 1
        else:
            og_palindrome_dict[char] = 1
