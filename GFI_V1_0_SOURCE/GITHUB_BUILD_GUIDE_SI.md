# GFI GitHub Actions Build – සිංහල මාර්ගෝපදේශය

## GitHub මඟින් APK සහ Windows EXE ලබාගැනීම

1. https://github.com/new වෙත ගොස් `GFI-V1` නමින් repository එකක් සාදන්න.
2. `GFI_V1_0_SOURCE_STARTER.zip` extract කරන්න.
3. Extract කළ folder එකේ ඇතුළත ඇති සියලුම files සහ `.github` hidden folder එක repository root එකට upload කරන්න.
4. GitHub repository එකේ **Actions** tab එක විවෘත කරන්න.
5. **GFI V1.0 - Build Android APK and Windows EXE** workflow එක තෝරන්න.
6. **Run workflow** ඔබන්න.
7. Build අවසන් වූ පසු workflow run එක විවෘත කර **Artifacts** යටතේ:
   - `GFI-Android-APK`
   - `GFI-Windows-EXE`
   බාගත කරන්න.

## Version Release එකක් සාදන ආකාරය

Repository එකේ code push කර අවසන් වූ පසු Git tag එකක් සාදන්න:

```bash
git tag v1.0.0
git push origin v1.0.0
```

මෙම tag එක push කළ විට Android APK සහ Windows EXE build වී GitHub Release එකට attach වේ.

## වැදගත් සටහන්

- GitHub repository එක තවම ඔබ වෙනුවෙන් නිර්මාණය කර නැත; එය ඔබගේ GitHub account එක තුළ සාදන්න.
- Windows EXE package එකේ executable එකට අමතරව Flutter runtime DLL සහ data files ද ඇතුළත් වේ. ZIP එක extract කර folder එකේ සියලු files එකට තබා `gfi_client.exe` run කරන්න.
- මෙය compile workflow එකකි. Code signing certificate, installer/MSI සහ auto-update පද්ධතිය වෙනම එකතු කළ යුතුය.
- GitHub Actions build සාර්ථක වීමෙන් backend/cloud service ස්වයංක්‍රීයව deploy නොවේ.
- Production API URL එක `--dart-define=GFI_API_URL=https://YOUR-API-DOMAIN` ලෙස build command එකට යොදන්න.
