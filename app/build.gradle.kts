import java.util.Properties

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.kotlin.serialization)
}

// Release signing is machine-local: keystore.properties + keystore/ are gitignored
// (backup: D:\My Project\Dropbox\Android\DotGlow\).
val keystorePropertiesFile = rootProject.file("keystore.properties")
val keystoreProperties = Properties().apply {
    if (keystorePropertiesFile.exists()) keystorePropertiesFile.inputStream().use { load(it) }
}

android {
    namespace = "com.electroiot.dotglow"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.electroiot.dotglow"
        minSdk = 26
        targetSdk = 36
        versionCode = 9
        versionName = "1.1.2"
        vectorDrawables { useSupportLibrary = true }
    }

    signingConfigs {
        if (keystorePropertiesFile.exists()) {
            create("release") {
                storeFile = rootProject.file(keystoreProperties.getProperty("storeFile"))
                storePassword = keystoreProperties.getProperty("storePassword")
                keyAlias = keystoreProperties.getProperty("keyAlias")
                keyPassword = keystoreProperties.getProperty("keyPassword")
            }
        }
    }

    buildTypes {
        release {
            if (keystorePropertiesFile.exists()) signingConfig = signingConfigs.getByName("release")
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
    testOptions {
        unitTests.all { test ->
            // ./gradlew testDebugUnitTest -PflashPort=COM5 -PflashImage=path/to/full.bin
            listOf("flashPort", "flashImage").forEach { k -> project.findProperty(k)?.let { test.systemProperty(k, it) } }
            test.testLogging { showStandardStreams = true }
        }
    }
    buildFeatures {
        compose = true
    }
}

// The app's own CHANGELOG.md is shown on the Updates page: copy it into the assets at build time.
val copyChangelog by tasks.registering(Copy::class) {
    from(rootProject.file("CHANGELOG.md"))
    rename { "changelog-app.md" }
    into(layout.buildDirectory.dir("generated/changelog"))
}
android.sourceSets.getByName("main").assets.srcDir(layout.buildDirectory.dir("generated/changelog"))
tasks.named("preBuild") { dependsOn(copyChangelog) }

dependencies {
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.lifecycle.runtime.ktx)
    implementation(libs.androidx.lifecycle.viewmodel.compose)
    implementation(libs.androidx.lifecycle.runtime.compose)
    implementation(libs.androidx.activity.compose)
    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.ui)
    implementation(libs.androidx.ui.graphics)
    implementation(libs.androidx.ui.tooling.preview)
    implementation(libs.androidx.material3)
    implementation(libs.androidx.material.icons.extended)
    implementation(libs.kotlinx.coroutines.android)
    implementation(libs.kotlinx.serialization.json)
    implementation(libs.androidx.biometric)
    // biometric 1.1.0 pulls fragment 1.2.5, whose FragmentActivity rejects Activity Result API request codes
    // ("Can only use lower 16 bits for requestCode") and crashed the Bluetooth permission request.
    implementation(libs.androidx.fragment)
    implementation(libs.usb.serial)
    debugImplementation(libs.androidx.ui.tooling)
    testImplementation(libs.junit)
    testImplementation(libs.jserialcomm)   // FlasherHardwareTest: flash a board on this computer
}
