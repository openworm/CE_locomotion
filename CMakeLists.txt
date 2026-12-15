cmake_minimum_required(VERSION 3.18)

# Single source of truth for the version: pyproject.toml
file(READ "${CMAKE_CURRENT_SOURCE_DIR}/pyproject.toml" _pyproject)
string(REGEX MATCH "\nversion = \"([^\"]+)\"" _ "${_pyproject}")
set(WORM2D_VERSION "${CMAKE_MATCH_1}")
if(NOT WORM2D_VERSION)
    message(FATAL_ERROR "Could not read version from pyproject.toml")
endif()
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS
    "${CMAKE_CURRENT_SOURCE_DIR}/pyproject.toml")

project(Worm2D VERSION ${WORM2D_VERSION} LANGUAGES CXX)

add_subdirectory(native)
add_subdirectory(legacy)
