"""
Quick test script to verify movie_id_finder works correctly
"""

from movie_id_finder import find_movie_id
import json


def test_single_movie():
    """Test finding a single movie ID"""
    print("Testing movie_id_finder with a single movie...\n")
    
    result = find_movie_id("Oppenheimer", 2023, headless=False)
    
    print("\n" + "="*60)
    print("RESULT:")
    print("="*60)
    print(json.dumps(result, indent=2))
    
    if result['imdb_id']:
        print("\n✅ Test PASSED - ID encontrado!")
    else:
        print("\n❌ Test FAILED - ID no encontrado")


if __name__ == '__main__':
    test_single_movie()
