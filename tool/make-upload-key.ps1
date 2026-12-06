# Creates the Google Play upload key for Der Die Das and prepares the GitHub secrets.
#
#   powershell -ExecutionPolicy Bypass -File tool\make-upload-key.ps1
#
# The key is saved OUTSIDE the repo (in your user folder). Back it up: if you
# lose it you must ask Google to reset the upload key before the next update.

$ErrorActionPreference = 'Stop'
$jks = Join-Path $env:USERPROFILE 'der-die-das-upload.jks'
$alias = 'upload'

$keytool = @(
    $(if ($env:JAVA_HOME) { Join-Path $env:JAVA_HOME 'bin\keytool.exe' }),
    'C:\Program Files\Android\Android Studio\jbr\bin\keytool.exe'
) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if (-not $keytool) { $keytool = 'keytool' }

if (Test-Path $jks) {
    Write-Host "A key already exists at $jks - not overwriting it." -ForegroundColor Yellow
} else {
    $secure = Read-Host 'Choose a password for the upload key (at least 6 characters)' -AsSecureString
    $pw = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure))
    & $keytool -genkeypair -v -keystore $jks -storetype PKCS12 -alias $alias -keyalg RSA -keysize 2048 -validity 10000 `
        -storepass $pw -keypass $pw -dname 'CN=Der Die Das, O=Netanel Ben-Shalom, C=CH' | Out-Null
    $pw = $null
    Write-Host "Key created: $jks" -ForegroundColor Green
}

[Convert]::ToBase64String([IO.File]::ReadAllBytes($jks)) | Set-Clipboard
Write-Host ''
Write-Host 'Now add 4 secrets at https://github.com/natibs/der-die-das/settings/secrets/actions (New repository secret):'
Write-Host '  UPLOAD_KEYSTORE_BASE64  = paste (it is already on your clipboard)'
Write-Host '  UPLOAD_KEYSTORE_PASSWORD = the password you just chose'
Write-Host "  UPLOAD_KEY_ALIAS         = $alias"
Write-Host '  UPLOAD_KEY_PASSWORD      = the same password'
Write-Host ''
Write-Host 'Then back up the .jks file and the password somewhere safe (e.g. a password manager).'
Read-Host 'Press Enter to close'
