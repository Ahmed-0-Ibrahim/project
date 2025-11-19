"""
Test Ollama Connection
"""

import requests

def test_ollama():
    """Test if Ollama is running"""
    try:
        # Test if Ollama API is accessible
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            models = response.json().get("models", [])
            print("✅ Ollama يعمل بشكل صحيح!")
            print(f"✅ تم العثور على {len(models)} نموذج مثبت")
            if models:
                print("\nالنماذج المثبتة:")
                for model in models:
                    print(f"  - {model.get('name', 'Unknown')}")
            else:
                print("\n⚠️ لا توجد نماذج مثبتة. قم بتحميل نموذج:")
                print("   ollama pull llama2")
            return True
        else:
            print(f"❌ Ollama يعمل لكن هناك مشكلة: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Ollama غير متاح على http://localhost:11434")
        print("\nالحلول:")
        print("1. تأكد من تشغيل Ollama")
        print("2. أعد تشغيل Terminal بعد التثبيت")
        print("3. جرب فتح Ollama من قائمة Start")
        return False
    except Exception as e:
        print(f"❌ خطأ: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("اختبار اتصال Ollama")
    print("=" * 50)
    print()
    test_ollama()

