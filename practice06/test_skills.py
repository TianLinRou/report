import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from skill_agent import list_available_skills, load_skill_content


def test_case_1():
    print("=" * 70)
    print("Test 1: User does not specify department, write May Day holiday notice")
    print("=" * 70)
    
    skills_result = list_available_skills()
    print(f"\nAvailable skills: {json.dumps(skills_result, ensure_ascii=False, indent=2)}")
    
    if skills_result.get('success') and skills_result.get('skills'):
        for skill in skills_result['skills']:
            if skill['name'] == 'notice':
                print(f"\nFound 'notice' skill, description: {skill['description']}")
                
                content_result = load_skill_content('notice')
                if content_result.get('success'):
                    print(f"\nSkill content:\n{content_result['content']}")
                
                print("\n" + "-" * 70)
                print("Expected output: Notice should start with 'XX部通知'")
                print("-" * 70)
                break
    else:
        print("\n[X] Could not find 'notice' skill")


def test_case_2():
    print("\n\n" + "=" * 70)
    print("Test 2: User specifies Sales Department, write May Day holiday notice")
    print("=" * 70)
    
    skills_result = list_available_skills()
    if skills_result.get('success') and skills_result.get('skills'):
        for skill in skills_result['skills']:
            if skill['name'] == 'notice':
                print(f"\nFound 'notice' skill")
                
                content_result = load_skill_content('notice')
                if content_result.get('success'):
                    print(f"\nSkill content:\n{content_result['content']}")
                
                print("\n" + "-" * 70)
                print("Expected output: Notice should start with '销售部通知'")
                print("-" * 70)
                break
    else:
        print("\n[X] Could not find 'notice' skill")


def main():
    print("Skill System Testing")
    print()
    
    test_case_1()
    test_case_2()
    
    print("\n\n" + "=" * 70)
    print("Test Instructions:")
    print("1. Test 1: When user does not specify department, system should use 'XX部通知'")
    print("2. Test 2: When user specifies 'Sales Department', system should use '销售部通知'")
    print("=" * 70)


if __name__ == '__main__':
    main()