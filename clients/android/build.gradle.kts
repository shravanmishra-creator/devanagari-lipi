plugins {
    kotlin("jvm") version "2.1.10"
}

repositories { mavenCentral() }

dependencies {
    implementation("com.squareup.retrofit2:retrofit:2.11.0")
    implementation("com.squareup.retrofit2:converter-gson:2.11.0")
}

kotlin.sourceSets.named("main") {
    kotlin.srcDir(".")
    kotlin.include("Lipi.kt")
}
