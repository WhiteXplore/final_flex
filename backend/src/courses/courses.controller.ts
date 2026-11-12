import {
  Controller,
  Get,
  Post,
  Body,
  Patch,
  Param,
  Delete,
  BadRequestException,
  ParseIntPipe,
} from '@nestjs/common';

import { CoursesService } from './courses.service';
import { CreateCourseDto } from './dto/create-course.dto';
import { UpdateCourseDto } from './dto/update-course.dto';

@Controller('courses')
export class CoursesController {
  constructor(private readonly coursesService: CoursesService) {}

  // CREATE SINGLE OR BULK COURSES
  @Post('add-courses')
  create(@Body() createCourseDto: CreateCourseDto | CreateCourseDto[]) {
    if (Array.isArray(createCourseDto)) {
      return this.coursesService.createMany(createCourseDto);
    }

    return this.coursesService.createSingleCourse(createCourseDto);
  }

  // GET ALL COURSES
  @Get('get-courses')
  findAll() {
    return this.coursesService.findAll();
  }

  // GET CURRICULUM REPORT
  @Get('get-report-curriculum-offer')
  findReportCurriculum() {
    return this.coursesService.findReportCurriculum();
  }

  // GET SINGLE COURSE
  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.coursesService.findOne(id);
  }

  // UPDATE COURSE DETAILS
  @Patch('update-course/:id')
  update(
    @Param('id', ParseIntPipe) id: number,
    @Body() updateCourseDto: UpdateCourseDto,
  ) {
    return this.coursesService.update(id, updateCourseDto);
  }

  // UPDATE COURSE OFFERING CONFIGURATION

  @Patch('update-course-offering/:id')
  updateCourseOffering(
    @Param('id', ParseIntPipe) id: number,
    @Body()
    payload: {
      number_of_hours: number;
      sequence_number: number;
    },
  ) {
    if (
      payload.number_of_hours === undefined ||
      !Number.isFinite(Number(payload.number_of_hours)) ||
      Number(payload.number_of_hours) <= 0
    ) {
      throw new BadRequestException(
        'Number of hours must be greater than zero.',
      );
    }

    if (
      payload.sequence_number === undefined ||
      !Number.isInteger(Number(payload.sequence_number)) ||
      Number(payload.sequence_number) < 1
    ) {
      throw new BadRequestException(
        'Sequence number must be a positive integer.',
      );
    }

    return this.coursesService.updateCourseOffering(id, {
      number_of_hours: Number(payload.number_of_hours),
      sequence_number: Number(payload.sequence_number),
    });
  }

  // CLEAR COURSE OFFERING CONFIGURATION
  @Patch('clear-course-offering/:id')
  clearCourseOffering(@Param('id', ParseIntPipe) id: number) {
    return this.coursesService.clearCourseOffering(id);
  }

  // DELETE COURSE
  @Delete('delete-id/:id')
  remove(@Param('id', ParseIntPipe) id: number) {
    return this.coursesService.remove(id);
  }
}
