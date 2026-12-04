derived_data := env("DERIVED_DATA_PATH", "build/DerivedData")
zip_dir := env("HOME") / "Downloads"
destination := "platform=macOS,arch=arm64"
project := "Underpressured.xcodeproj"
# Brackets stop pkill/pgrep from matching the recipe's own shell.
dev_proc := "Debug/Underpressured[.]app/Contents/MacOS/Underpressured"

# List the available recipes.
default:
    @just --list

# Build or reuse the cached native dependencies.
deps:
    scripts/build-deps.sh

# Build the Debug app, quit a running Debug instance, and open the new one.
run: deps
    xcodebuild -project {{project}} -scheme Underpressured -configuration Debug -derivedDataPath "{{derived_data}}/direct" \
        -destination '{{destination}}' -skipPackageUpdates -disableAutomaticPackageResolution -quiet build
    @if pkill -f '{{dev_proc}}'; then while pgrep -f '{{dev_proc}}' >/dev/null; do sleep 0.1; done; fi
    open -n -a "{{justfile_directory()}}/{{derived_data}}/direct/Build/Products/Debug/Underpressured.app"

# Run the CI test script.
test:
    scripts/test.sh

# Build a ZIP in ~/Downloads: dev, release, or mas-release. Add --force for a clean build.
build target force='':
    @case {{quote(force)}} in ''|--force) ;; *) printf 'Unknown build option: %s\n' {{quote(force)}} >&2; exit 1 ;; esac
    @just deps
    @just {{quote('_build-' + target)}} {{quote(force)}}

# Build Debug and zip it as Underpressured-dev.zip.
_build-dev force='':
    xcodebuild -project {{project}} -scheme Underpressured -configuration Debug -destination '{{destination}}' -derivedDataPath "{{derived_data}}/direct" {{if force == '--force' { 'clean' } else { '' }}} build
    @just _zip direct Debug Underpressured-dev.zip

# Build Release with Sparkle and zip it as Underpressured-release.zip. Needs SPARKLE_FEED_URL and SPARKLE_PUBLIC_ED_KEY.
_build-release force='':
    xcodebuild -project {{project}} -scheme Underpressured -configuration Release -destination '{{destination}}' -derivedDataPath "{{derived_data}}/direct" {{if force == '--force' { 'clean' } else { '' }}} build
    @just _zip direct Release Underpressured-release.zip

# Build the sandboxed updater-free Release, signed ad hoc, and zip it as Underpressured-mas-release.zip.
_build-mas-release force='':
    xcodebuild -project {{project}} -scheme UnderpressuredUpdaterFree -configuration Release -destination '{{destination}}' -derivedDataPath "{{derived_data}}/updater-free" {{if force == '--force' { 'clean' } else { '' }}} build \
        CODE_SIGN_IDENTITY="-" CODE_SIGN_STYLE=Manual
    @just _zip updater-free Release Underpressured-mas-release.zip

_zip variant config name:
    ditto -c -k --sequesterRsrc --keepParent "{{derived_data}}/{{variant}}/Build/Products/{{config}}/Underpressured.app" "{{zip_dir}}/{{name}}"
    @printf 'Created %s\n' "{{zip_dir}}/{{name}}"
