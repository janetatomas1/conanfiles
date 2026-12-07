from conan import ConanFile
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain


class IroncastExtras(ConanFile):
    name = "ironcast-extras"
    version = "0.1.0"
    license = "MIT"
    author = "Tomas Janeta tomas.janeta@proton.me>"
    url = "https://github.com/janetatomas1/ironcast-extras.git"
    settings = "os", "compiler", "build_type", "arch"
    exports_sources = "src/*", "include/*"

    # Add-on libraries to build, each with its own dependencies: ironcast::charts (ImPlot / ImPlot3D).
    options = {
        "charts": [True, False],
    }
    default_options = {
        "charts": True,
    }

    def requirements(self):
        # 0.x: a minor version may break the API, so stay within one.
        self.requires("ironcast/[>=0.5 <0.6]", transitive_headers=True)

        if self.options.charts:
            for r in ["implot/1.0", "implot3d/1.0"]:
                self.requires(r, transitive_headers=True)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.variables["IRONCAST_EXTRAS_CHARTS"] = bool(self.options.charts)
        tc.generate()
        deps = CMakeDeps(self)
        deps.generate()

    def source(self):
        self.run(
            f"git clone {self.url} {self.name} --recursive && cd {self.name} && git checkout {self.version}",
            cwd=self.source_folder,
        )

    def _configure_cmake(self):
        cmake = CMake(self)
        cmake.configure(
            build_script_folder=f"{self.build_folder}/{self.name}"
        )
        return cmake

    def build(self):
        cmake = self._configure_cmake()
        cmake.build()

    def package(self):
        cmake = self._configure_cmake()
        cmake.install()

    def package_info(self):
        if self.options.charts:
            self.cpp_info.libs = ["ironcast_charts"]
