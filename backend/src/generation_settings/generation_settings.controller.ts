import {
  Controller,
  Get,
  Post,
  Body,
  Patch,
  Param,
  Delete,
  Query,
  ParseIntPipe,
  DefaultValuePipe,
  ParseIntPipe as IntPipe,
} from '@nestjs/common';

import { GenerationSettingsService } from './generation_settings.service';

import { CreateGenerationSettingDto } from './dto/create-generation_setting.dto';
import { UpdateGenerationSettingDto } from './dto/update-generation_setting.dto';

@Controller('generation-settings')
export class GenerationSettingsController {
  constructor(
    private readonly generationSettingsService: GenerationSettingsService,
  ) {}

  // CREATE
  @Post()
  create(@Body() createGenerationSettingDto: CreateGenerationSettingDto) {
    return this.generationSettingsService.create(createGenerationSettingDto);
  }

  // GET ALL
  @Get()
  findAll() {
    return this.generationSettingsService.findAll();
  }

  // GET ACTIVE BY SCHOOL YEAR AND SEMESTER
  @Get('active')
  findActive(
    @Query('school_year') schoolYear: string,
    @Query('semester', ParseIntPipe) semester: number,
  ) {
    return this.generationSettingsService.findActive(schoolYear, semester);
  }

  // GET ONE
  @Get(':id')
  findOne(@Param('id', ParseIntPipe) id: number) {
    return this.generationSettingsService.findOne(id);
  }

  // UPDATE
  @Patch(':id')
  update(
    @Param('id', ParseIntPipe) id: number,
    @Body() updateGenerationSettingDto: UpdateGenerationSettingDto,
  ) {
    return this.generationSettingsService.update(
      id,
      updateGenerationSettingDto,
    );
  }

  // ACTIVATE
  @Patch(':id/activate')
  activate(@Param('id', ParseIntPipe) id: number) {
    return this.generationSettingsService.activate(id);
  }

  // DELETE
  @Delete(':id')
  remove(@Param('id', ParseIntPipe) id: number) {
    return this.generationSettingsService.remove(id);
  }
}
