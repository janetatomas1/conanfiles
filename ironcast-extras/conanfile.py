import os

from conan import ConanFile
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain


class IroncastExtras(ConanFile):
    name = "ironcast-extras"
    license = "MIT"
    author = "Tomas Janeta tomas.janeta@proton.me>"
    url = "https://github.com/janetatomas1/ironcast.git"
    settings = "os", "compiler", "build_type", "arch"
    exports_sources = "src/*", "include/*"

    # Add-on libraries to build, each named after the library it wraps: ironcast::implot (ImPlot / ImPlot3D),
    # ironcast::inspector (widget inspector plugin) and ironcast::background (window backgrounds plugin), neither
    # with an extra dependency.
    options = {
        "implot": [True, False],
        "inspector": [True, False],
        "background": [True, False],
    }
    default_options = {
        "implot": True,
        "inspector": True,
        "background": True,
    }

    def set_version(self):
        # Lives in the ironcast repository (extras/) and shares its version, see ironcast/conanfile.py.
        self.version = self.version or "0.6.0"

    def requirements(self):
        self.requires(f"ironcast/{self.version}", transitive_headers=True)

        if self.options.implot:
            for r in ["implot/1.0", "implot3d/1.0"]:
                self.requires(r, transitive_headers=True)

    def build_requirements(self):
        self.test_requires("gtest/1.17.0")

    def generate(self):
        tc = CMakeToolchain(self)
        tc.variables["IRONCAST_EXTRAS_IMPLOT"] = bool(self.options.implot)
        tc.variables["IRONCAST_EXTRAS_INSPECTOR"] = bool(self.options.inspector)
        tc.variables["IRONCAST_EXTRAS_BACKGROUND"] = bool(self.options.background)
        tc.generate()
        deps = CMakeDeps(self)
        deps.generate()

    def source(self):
        self.run(
            f"git clone {self.url} ironcast --recursive && cd ironcast && git checkout {self.version}",
            cwd=self.source_folder,
        )

    def _configure_cmake(self):
        cmake = CMake(self)
        cmake.configure(
            build_script_folder=f"{self.build_folder}/ironcast/extras"
        )
        return cmake

    def build(self):
        cmake = self._configure_cmake()
        cmake.build()

    def package(self):
        cmake = self._configure_cmake()
        cmake.install()

    def package_info(self):
        # ironcast-extras installs its own CMake package (find_package(ironcast-extras COMPONENTS implot), see
        # cmake/ironcast-extrasConfig.cmake.in), like ironcast: dependents use it, not a CMakeDeps one.
        self.cpp_info.set_property("cmake_find_mode", "none")
        self.cpp_info.builddirs = [os.path.join("lib", "cmake", "ironcast-extras")]
