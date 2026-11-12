import {
  Controller,
  Get,
  Post,
  Body,
  Patch,
  Param,
  Delete,
  UseInterceptors,
  UploadedFile,
  BadRequestException,
} from '@nestjs/common';
import { FileInterceptor } from '@nestjs/platform-express';
import { UserService } from './user.service';
import { CreateUserDto, ImportUserDto } from './dto/create-user.dto';
import { UpdateUserDto } from './dto/update-user.dto';
import { ImportExpertiseDto } from './dto/import-expertise.dto';
import * as XLSX from 'xlsx';

@Controller('users')
export class UserController {
  constructor(private readonly userService: UserService) {}

  @Post('assign-expertise')
  async assignExpertise(@Body() body: any) {
    return this.userService.assignExpertise(body);
  }
  // CREATE USER
  @Post()
  async create(@Body() createUserDto: CreateUserDto) {
    return this.userService.create(createUserDto);
  }

  // GET ALL USERS
  @Get('get-users')
  async findAll() {
    return this.userService.findAll();
  }

  // ===============================
  // IMPORT USERS
  // ===============================
  @Post('import-users')
  @UseInterceptors(FileInterceptor('file'))
  async importUsers(@UploadedFile() file: Express.Multer.File) {
    if (!file) {
      throw new BadRequestException('No file uploaded');
    }

    if (!file.originalname.endsWith('.xlsx')) {
      throw new BadRequestException('Only .xlsx files are allowed');
    }

    try {
      const workbook = XLSX.read(file.buffer, { type: 'buffer' });
      const sheetName = workbook.SheetNames[0];
      const worksheet = workbook.Sheets[sheetName];

      const rawData: any[] = XLSX.utils.sheet_to_json(worksheet, {
        raw: false,
        defval: '',
      });

      if (!rawData.length) {
        throw new BadRequestException('Excel file is empty');
      }
      const importData: ImportUserDto[] = rawData.map((row) => ({
        first_name: String(row['First Name'] || row['first_name'] || '').trim(),
        last_name: String(row['Last Name'] || row['last_name'] || '').trim(),
        email: String(row['Email'] || row['email'] || '').trim(),
        role: String(row['Role'] || row['role'] || '').trim(),
        program: String(row['Program'] || row['program'] || '').trim(),
        department: String(row['Department'] || row['department'] || '').trim(),
        designation: String(
          row['Designation'] || row['designation'] || '',
        ).trim(),
        unit_load: Number(row['Unit'] || row['unit_load'] || 0),
        employment_type: String(
          row['Employment Type'] || row['employment_type'] || '',
        ).trim(),
        college_branch: String(
          row['Branch Coordinator'] ??
            row['branch_coordinator'] ??
            row['college_branch'] ??
            '',
        ).trim(),
      }));

      const results = await this.userService.importUsers(importData);

      return {
        message: 'Users imported successfully',
        ...results,
      };
    } catch (error) {
      throw new BadRequestException(`Failed to process file: ${error.message}`);
    }
  }

  // ===============================
  // IMPORT USER EXPERTISE
  // ===============================
  @Post('import-expertise')
  @UseInterceptors(FileInterceptor('file'))
  async importExpertise(@UploadedFile() file: Express.Multer.File) {
    if (!file) {
      throw new BadRequestException('No file uploaded');
    }

    if (!file.originalname.endsWith('.xlsx')) {
      throw new BadRequestException('Only .xlsx files are allowed');
    }

    try {
      const workbook = XLSX.read(file.buffer, { type: 'buffer' });
      const sheetName = workbook.SheetNames[0];
      const worksheet = workbook.Sheets[sheetName];

      const rawData: any[] = XLSX.utils.sheet_to_json(worksheet, {
        raw: false,
        defval: '',
      });

      if (!rawData.length) {
        throw new BadRequestException('Excel file is empty');
      }

      const importData: ImportExpertiseDto[] = rawData.map((row) => ({
        instructor_name:
          row['Instructors Name'] ||
          row['Instructor Name'] ||
          row['Instructor'] ||
          row['instructor_name'] ||
          '',

        course_code:
          row['Course Code'] ||
          row['course_code'] ||
          row['Course'] ||
          row['Code'] ||
          '',

        course_title:
          row['Course Title'] || row['course_title'] || row['Title'] || '',

        course_semester: row['Course Semester'] || row['course_semester'] || '',
      }));

      const results = await this.userService.importExpertise(importData);

      return {
        message: 'Expertise imported successfully',
        ...results,
      };
    } catch (error) {
      throw new BadRequestException(`Failed to process file: ${error.message}`);
    }
  }

  // ===============================
  // GET USER BY ID
  // ===============================
  @Get(':id')
  async findOne(@Param('id') id: string) {
    return this.userService.findOne(+id);
  }

  // ===============================
  // UPDATE USER
  // ===============================
  @Patch(':id')
  async update(@Param('id') id: string, @Body() updateUserDto: UpdateUserDto) {
    return this.userService.update(+id, updateUserDto);
  }

  // ===============================
  // DELETE USER
  // ===============================
  @Delete(':id')
  async remove(@Param('id') id: string) {
    return this.userService.remove(+id);
  }
}
