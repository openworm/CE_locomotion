cmake_minimum_required(VERSION 3.18)
project(Worm2D VERSION 0.1.0 LANGUAGES CXX)

add_subdirectory(native)
add_subdirectory(legacy)

install(FILES F2_fig_behavior.py DESTINATION .)
