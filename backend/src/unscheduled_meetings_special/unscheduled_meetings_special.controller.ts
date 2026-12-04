import {
  Controller,
  Get,
  Post,
  Body,
  Patch,
  Param,
  Delete,
} from '@nestjs/common';

import { UnscheduledMeetingsSpecialService } from './unscheduled_meetings_special.service';

import { CreateUnscheduledMeetingsSpecialDto } from './dto/create-unscheduled_meetings_special.dto';

import { UpdateUnscheduledMeetingsSpecialDto } from './dto/update-unscheduled_meetings_special.dto';

@Controller('unscheduled-meetings-special')
export class UnscheduledMeetingsSpecialController {
  constructor(private readonly service: UnscheduledMeetingsSpecialService) {}

  // ==========================================
  // SINGLE SPECIAL MEETING
  // ==========================================
  @Post()
  create(@Body() createDto: CreateUnscheduledMeetingsSpecialDto) {
    return this.service.createOne(createDto);
  }

  // ==========================================
  // BULK SPECIAL MEETINGS
  // ==========================================
  @Post('add-unscheduled-meetings-special')
  createMany(@Body() body: any) {
    return this.service.create(
      body.meetings || body,
      body.override || false,
      body.restore || false,
    );
  }

  // ==========================================
  // GET ALL SPECIAL MEETINGS
  // ==========================================
  @Get('get-all-unscheduled-meetings-special')
  findAll() {
    return this.service.findAll();
  }

  // ==========================================
  // GET ONE SPECIAL MEETING
  // ==========================================
  @Get(':id')
  findOne(@Param('id') id: string) {
    return this.service.findOne(+id);
  }

  // ==========================================
  // UPDATE SPECIAL MEETING
  // ==========================================
  @Patch(':id')
  update(
    @Param('id') id: string,
    @Body() updateDto: UpdateUnscheduledMeetingsSpecialDto,
  ) {
    return this.service.update(+id, updateDto);
  }

  // ==========================================
  // DELETE SPECIAL MEETING
  // ==========================================
  @Delete(':id')
  remove(@Param('id') id: string) {
    return this.service.remove(+id);
  }
}
